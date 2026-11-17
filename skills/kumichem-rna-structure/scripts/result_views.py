"""Small presentation views over immutable scientific evidence.

No inference, thresholds, intended-target exclusions or original stored values
are changed. Full results remain available through ?view=full.
"""
from itertools import groupby
import math

_VERBOSE={'reference_manifest','validation','ome_validation','model_inputs','excluded_model_inputs','applicability_contract','agent_prompt','agent_input','source_profile','training_data','model_card','reference_sources','provenance','input_schema','ui_options'}

def select(row, *names):
    return {name:row[name] for name in names if name in row and row[name] is not None}

def optional(row, *names):
    return {name:row[name] for name in names if name in row and row[name] not in (None,[],{})}

def runs(values):
    if not isinstance(values,list):return values
    return '/'.join(str(value)+(('×'+str(len(list(group)))) if value!='TERMINAL' else '') for value,group in groupby(values))

def bounded(value):
    """Unknown payloads get explicitly marked previews, never silent truncation."""
    if isinstance(value,dict):return {k:(v if k in {'warnings','applicability_warnings','failures','uncertain','interpretation_checks'} else bounded(v)) for k,v in value.items() if k not in _VERBOSE}
    if isinstance(value,list):
        if len(value)>10:return {'items':[bounded(v) for v in value[:10]],'total_items':len(value),'truncated':True}
        return [bounded(v) for v in value]
    if isinstance(value,str) and len(value)>500:return {'preview':value[:500],'characters':len(value),'truncated':True}
    return value

def stats(values):
    if not isinstance(values,list):return None
    if not values:return {'length':0}
    if any(type(v) not in (int,float) or not math.isfinite(v) for v in values):return {'length':len(values),'status':'non_numeric_or_nonfinite'}
    return {'length':len(values),'min':min(values),'max':max(values),'mean':sum(values)/len(values)}

def compact_result(tool,body):
    if not isinstance(body,dict):return bounded(body)
    if tool in {'structrfm','mrnabert','orthrus','derna','na_mpnn','rhodesign','ribodiffusion','clinaso'}:
        return compact_rna_result(body)
    if tool=='rna_analysis':
        return {'results':[select(r,'id','analysis','status','method','mfe_kcal_mol','ensemble_free_energy_kcal_mol','energy_kcal_mol','total_energy_kcal_mol','duplex_energy_kcal_mol','opening_energy_kcal_mol','warnings','error','scope','warning','base_pairs') for r in body.get('results',[])],'file_count':len(body.get('files',[])),'files':[select(f,'name','size','sha256','content_type') for f in body.get('files',[])[:8]]}
    if tool=='rna_probing':
        files=body.get('files',[])
        return {'results':[select(r,'id','pipeline','status','quality_status','processed_reads','retained_reads','retained_positions','normalized_positions','cluster_counts','seconds','warnings','error','artifact_truncated') for r in body.get('results',[])],
                'file_count':len(files),'files':[select(f,'name','size','sha256','content_type') for f in files[:8]],
                **({'files_preview_only':True} if len(files)>8 else {})}
    if tool in {'oligo_design','complementarity_scan','gwas_catalog','gnomad','dna_optimize'}:
        fields={
            'oligo_design':('length','gc_percent','maximum_homopolymer','tm_c','scope','sugar_mods','backbone_mods','seed_5to3'),
            'complementarity_scan':('match_count','transcripts_hit','longest_contiguous_match','count_unit'),
            'gwas_catalog':('total_matches','returned_records','retrieval_complete'),
            'gnomad':('gene','reference_genome','evidence_available','loeuf'),
            'dna_optimize':('sequence','constraints_passed','translation_preserved','failure'),
        }[tool]
        rows=[]
        for raw in body.get('results',[]):
            row=select(raw,'id','status','error',*fields)
            if tool=='oligo_design' and 'candidates' in raw:row['candidate_count']=len(raw['candidates'])
            if tool=='dna_optimize':row['unmet_constraints']=[c['specification'] for c in raw.get('constraint_checks',[]) if not c['passed']]
            if tool=='complementarity_scan' and raw.get('reference_N_bases'):row['warning']='Reference includes unknown bases; count does not establish off-target clearance.'
            rows.append(row)
        return {'results':rows}
    if tool=='mrna_optimize':
        return {'results':[{'id':entry.get('id'),'status':entry.get('status'),
            'method_id':entry.get('result',{}).get('method_id'),
            'candidates':[{'id':c['id'],'profile':c['profile'],'translation_verified':c['translation_verified'],
                'objective_met':c['objective_met'],'metrics':select(c['metrics'],'global_gc_pct','gc3_pct','cai','five_prime_mfe','unmet_objectives')}
                for c in entry.get('result',{}).get('candidates',[])],
            'warnings':entry.get('result',{}).get('warnings',[])} for entry in body.get('results',[])]}
    if tool in {'sirna_candidates','sirna_specificity','mrna_design'}:
        rows=[]
        for entry in body.get('results',[]):
            raw=entry.get('result') or {};row=select(entry,'id','status','error')
            if tool=='sirna_candidates':
                row.update(select(raw,'n_candidates','returned_candidates','candidates_truncated'))
                row['candidates']=[select(c,'start_1based','end_1based','rules','reynolds_score','amarzguioui_score','guide_seed_tm_c','passenger_seed_tm_c','gc_percent') for c in raw.get('candidates',[])[:5]]
                if len(raw.get('candidates',[]))>5:row['candidate_preview_only']=True
            elif tool=='mrna_design':
                row.update(select(raw,'lambda','cai','folding_free_energy_kcal_mol','translation_verified'))
                row['length_nt']=len(raw.get('mrna_sequence',''))
                row['use_restriction']='Internal research only; no modified-base calibration'
            else:
                card=raw.get('specificity_summary',raw.get('count_summary',{}))
                valid=card.get('contract_version')=='sirna_refseq_complement_counts_v1' and card.get('aggregation_complete') is True and type(card.get('non_intended_hit_count')) is int
                row['non_intended_hit_count']=card.get('non_intended_hit_count') if valid else None
                if not valid:row['warning']='Complementary count unavailable under this result contract; inspect full evidence before comparison.'
                elif not any(card.get('intended_scope',{}).values()):row['warning']='No intended target selected; count may include the target.'
            row.update(optional(raw,'warnings','applicability_warnings'))
            rows.append(row)
        return {'results':rows}
    if tool=='sequence_search':
        rows=[]
        for entry in body.get('results',[]):
            raw=entry.get('result',{});counts=raw.get('count_summary',{})
            row=select(entry,'id','database')
            target_selected=bool(counts.get('intended_gene_ids') or counts.get('intended_accessions'))
            field='off_target_hits' if target_selected else 'complementary_hits'
            bins=counts.get('alignment_counts_by_distance',{}).get('unintended_complementary')
            valid=(counts.get('aggregation_complete') is True and raw.get('status')=='completed'
                   and isinstance(bins,dict) and all(type(v) is int and v>=0 for v in bins.values()))
            row[field]=sum(bins.values()) if valid else None
            if raw.get('alignment_contract')=='indexed_start_count_v1':
                value=counts.get('indexed_hit_counts',{}).get('unintended_complementary')
                valid=counts.get('aggregation_complete') is True and raw.get('status')=='completed' and type(value) is int and value>=0
                row[field]=value if valid else None
                row['count_mode']='indexed'
            warnings=[]
            if not valid:warnings.append('Count unavailable: search incomplete or counts missing.')
            if not target_selected:warnings.append('No target selected; matches may include the intended target.')
            if counts.get('ambiguous_reference_alignment_count',0):
                warnings.append('Some reference bases are unknown; inspect full evidence before interpreting this count.')
            if warnings:row['warning']=' '.join(warnings)
            row.update(optional(raw,'error','warnings','applicability_warnings'))
            rows.append(row)
        return {'results':rows,**optional(body,'failures','uncertain','warnings')}
    if tool=='aso_activity':
        rows=[]
        for raw in body.get('predictions',[body]):
            row=select(raw,'id','predicted_inhibition_percent')
            row.update(optional(raw,'error','applicability_warnings','chemistry_substitutions'))
            if raw.get('status') in {'failed','error'}:row['status']=raw['status']
            rows.append(row)
        return {'predictions':rows,**optional(body,'warnings')}
    if tool in {'rna_structure','rnafm','rna_reactivity'}:
        rows=[]
        for raw in body.get('predictions',[body]):
            row=select(raw,'id','mfe_kcal_mol')
            row.update(optional(raw,'error','warnings','applicability_warnings'))
            if raw.get('status') in {'failed','error'}:row['status']=raw['status']
            sequence=raw.get('sequence',raw.get('rna_sequence'))
            if isinstance(sequence,str):row['sequence_length']=len(sequence)
            if tool=='rna_reactivity':
                row.update({key+'_summary':stats(raw[key]) for key in ('reactivity_2a3','reactivity_dms') if key in raw})
            rows.append(row)
        return {'predictions':rows,**optional(body,'warnings')}
    if tool.startswith('oligo_toxicity') and tool!='oligo_toxicity_template':
        rows=[]
        for raw in body.get('results',[{'result':body}]):
            data=raw.get('result',{});prediction=data.get('prediction',{})
            row=select(raw,'id','index','error')
            row.update(select(prediction,'endpoint','unit','units','response_direction'))
            if prediction.get('label_unit'):row['unit']=prediction['label_unit']
            if 'value' in prediction:row['score']=prediction['value']
            entry=data.get('agent_input',{}).get('entry',{})
            if entry.get('name'):row['id']=entry['name'];row.pop('index',None)
            row.update(optional(data,'warnings','applicability_warnings'))
            applicability=data.get('agent_input',{}).get('applicability',{})
            if applicability.get('warning'):row['applicability_warnings']=[*row.get('applicability_warnings',[]),applicability['warning']]
            if raw.get('status') in {'failed','error'}:row['status']=raw['status']
            rows.append(row)
        for notice in body.get('interpretation_checks',[]):
            index=notice.get('result_index',0)
            if isinstance(index,int) and 0<=index<len(rows):
                row=rows[index];row.pop('response_direction',None)
                if notice.get('audited_scale_matches_response') is False or notice.get('audited_artifact_matches_response') is False:
                    row['warning']='Score direction is unresolved; do not rank candidates until the scale is audited.'
                else:
                    row['response_direction']='Lower raw calcium scores indicate greater acute neurotoxicity in the source assay.'
                    row['warning']='Verified model-specific direction. This score is not an absolute safety cutoff.' if notice.get('status')=='direction_verified' else 'Provider direction metadata was corrected for this audited raw scale. This score is not an absolute safety cutoff.'
        return {'results':rows,**optional(body,'warnings')}
    if tool in {'rnahybrid_energy','rnahybrid_energy_batch','rnahybrid_predict'}:
        if tool=='rnahybrid_energy':return {**select(body,'mfe','pvalue'),**optional(body,'error','warnings')}
        if tool=='rnahybrid_energy_batch':
            return {'results':[{'query':query,**select(row,'mfe','pvalue'),**optional(row,'error','warnings')} for query,row in body.get('results',{}).items()],**optional(body,'error','warnings')}
        return {'hits':[select(row,'position','mfe','pvalue') for row in body.get('hits',[])],**optional(body,'error','warnings')}
    if tool=='rna_transcript':
        result=select(body,'resolved_accession','error','warnings')
        if isinstance(body.get('sequence_dna'),str):result['sequence_length']=len(body['sequence_dna'])
        if body.get('resolution',{}).get('method')=='ncbi_gene_species_refseq_search':
            result['warning']='First NCBI-ranked transcript selected automatically; confirm the isoform before design.'
        return result
    if tool=='ensembl_gene':
        transcripts=body.get('Transcript',[])
        return {**select(body,'assembly_name','seq_region_name'), 'transcript_count':len(transcripts),
                'transcripts':[dict(select(row,'id','display_name'),exon_count=len(row.get('Exon',[]))) for row in transcripts[:10]],
                **({'truncated':True} if len(transcripts)>10 else {}),**optional(body,'error','warnings')}
    if tool=='literature_search':
        return {'papers':[select(row,'paperId','title','year','doi','pmid','pmcid') for row in body.get('papers',[])],**optional(body,'failure','warnings')}
    if tool=='web_search':
        return {**select(body,'status','reason'),'results':[select(row,'title','url') for row in body.get('results',[])],**optional(body,'error','warnings')}
    if tool=='paper_pdf':
        return {**select(body,'status','filename','size','reason'),**({'title':body['info']['title']} if body.get('info',{}).get('title') else {}),**optional(body,'error','warnings')}
    if tool=='paper_supplements':
        return {**select(body,'status','reason','failed_count'),'files':[select(row,'filename','size') for row in body.get('files',[])],**optional(body,'error','warnings')}
    return bounded(body)


def compact_rna_result(body):
    """Preserve scientific meaning and candidates; omit only large feature/PDB data."""
    fields = ('id','status','operation','sequence','dot_bracket','embedding_dimension',
              'candidate_count','chain_id','native_sequence','parameters','conditioning_context','selected_input_sha256','translation_preserved','score','direction','chemistry_modeled',
              'variant_count','count_unit','retrieval_complete','assembly','reference','contig',
              'start_1based','end_1based','references','method','gap_search_performed',
              'orthology_verified_by_tool','seed','temperature','warnings','error')
    rows = []
    for raw in body.get('results', []):
        row = {key:raw[key] for key in fields if key in raw}
        if 'candidates' in raw:
            row['candidates'] = [{key:value for key,value in candidate.items()
                                  if key not in {'raw_output','assigned_backbone_pdb'}}
                                 for candidate in raw['candidates']]
        rows.append(row)
    return {'model':body.get('model') or body.get('provenance',{}).get('model'), 'results':rows,
            **{key:body[key] for key in ('source_commit','weights_revision','codon_usage','interpretation','provenance','warnings','checkpoint','checkpoint_sha256') if key in body},
            'large_arrays_in_full_result':True}
