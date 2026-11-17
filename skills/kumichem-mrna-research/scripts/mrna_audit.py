"""Independent arithmetic/identity audit of a completed mRNA API archive.

Does not execute archived code, alter predictions, or certify clinical efficacy.
The report and original validator remain unchanged. Unknown schemas fail closed.
"""
import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import zipfile


class DirectoryArtifacts:
    """Read explicit artifact paths in a live session; never scan or execute it."""
    def __init__(self, root, artifact_map=None):
        self.root=Path(root).resolve()
        self.artifact_map=dict(artifact_map or {})
    def __enter__(self): return self
    def __exit__(self,*args): return False
    def read(self,name):
        path=(self.root/self.artifact_map.get(name,name)).resolve()
        if not path.is_relative_to(self.root):
            raise ValueError('Artifact path outside session')
        return path.read_bytes()


def supported_score_definitions():
    """Return the versioned formula contract used by the arithmetic checker."""
    return {
        'initiation_30': '20*clip((DG45+15)/15,0,1) + 10*clip(1-abs(GC45-50)/15,0,1)',
        'stability_25': '25*(maximum_candidate_MFE-candidate_MFE)/(maximum_candidate_MFE-minimum_candidate_MFE); candidate-relative',
        'composition_20': '10*I(60<=GC<=65)+10*I(GC3>75)',
        'cai_15': '15*clip(1-abs(CAI-0.90)/0.10,0,1)',
        'purity_10': '2 each for zero rare codons, zero forbidden motifs, zero homopolymer runs, zero splice proxies, max CpG/30nt<=3',
        'score': 'sum components, clipped to 1..100',
    }


def audit_score_components(rows, definitions):
    """Replay explicit formulas without eval; not experimental validation."""
    expected=supported_score_definitions()
    if any(definitions.get(k) != v for k,v in expected.items()):
        return [dict(id='score_formula_contract',status='FAIL',detail='Unsupported or missing explicit formula; independent review required')]
    checks=[]
    try:
        energies=[float(r['global_mfe']) for r in rows]
        if not energies or not all(math.isfinite(v) for v in energies) or max(energies)==min(energies):
            raise ValueError('Undefined candidate-relative stability normalization')
        clip=lambda v:max(0.,min(1.,v))
        for row in rows:
            def value(k):
                v=float(row[k])
                if not math.isfinite(v):raise ValueError('Nonfinite '+k)
                return v
            values={
                'score_initiation':20*clip((value('five_prime_mfe')+15)/15)+10*clip(1-abs(value('gc5_pct')-50)/15),
                'score_stability':25*(max(energies)-value('global_mfe'))/(max(energies)-min(energies)),
                'score_composition':10*(60<=value('global_gc_pct')<=65)+10*(value('gc3_pct')>75),
                'score_cai':15*clip(1-abs(value('cai')-.90)/.10),
                'score_purity':2*sum(value(k)==0 for k in ('rare_codon_count','forbidden_motif_hits','homopolymer_hits','splice_proxy_hits'))+2*(value('max_cpg_per_30nt')<=3),
            }
            values['score']=max(1.,min(100.,sum(values.values())))
            for k,v in values.items():
                actual=value(k)
                checks.append(dict(id=row['candidate']+':formula:'+k,status='PASS' if math.isclose(actual,v,rel_tol=1e-6,abs_tol=1e-5) else 'FAIL',detail={'recomputed':v,'reported':actual}))
    except (KeyError,ValueError,TypeError) as exc:
        checks.append(dict(id='score_formula_inputs',status='FAIL',detail=str(exc)))
    return checks


def audit(archive, artifact_map=None):
    from Bio import SeqIO
    from Bio.Seq import Seq
    checks=[]
    measurements=[]
    def check(name, passed, detail=None):
        checks.append(dict(id=name,status='PASS' if passed else 'FAIL',detail=detail))
    def near(a,b): return math.isclose(float(a),float(b),rel_tol=1e-6,abs_tol=1e-5)
    def dna(s): return str(s).upper().replace('U','T')
    if artifact_map and not Path(archive).is_dir():
        raise ValueError('Explicit artifact mapping requires an extracted directory')
    reader=DirectoryArtifacts(archive,artifact_map) if Path(archive).is_dir() else zipfile.ZipFile(archive)
    with reader as z:
        if isinstance(z,zipfile.ZipFile) and len(z.namelist()) != len(set(z.namelist())):
            raise ValueError('Duplicate archive entries')
        def obj(name): return json.loads(z.read(name))
        def rows(name,delimiter=','):
            return list(csv.DictReader(io.StringIO(z.read(name).decode()),delimiter=delimiter))
        manifest=obj('final_report_manifest.json')
        manifest_sha256=hashlib.sha256(z.read('final_report_manifest.json')).hexdigest()
        report_path=manifest.get('archive_report_path',manifest['report_path'])
        check('report_hash',hashlib.sha256(z.read(report_path)).hexdigest()==manifest['report_sha256'])
        for entry in manifest['artifacts']:
            path=entry.get('archive_path',entry['path'])
            check('artifact_hash:'+path,hashlib.sha256(z.read(path)).hexdigest()==entry['sha256'])
        fasta=list(SeqIO.parse(io.StringIO(z.read('mrna_candidates.fasta').decode()),'fasta'))
        seqs={r.id:dna(r.seq) for r in fasta}
        check('four_unique_fasta_ids',len(fasta)==len(seqs)==4)
        ref=obj('reference_verification.json')
        wt=dna(ref['cds_dna'])
        check('reference_cds_hash',hashlib.sha256(wt.encode()).hexdigest()==ref['cds_sha256'])
        transcript=SeqIO.read(io.StringIO(z.read(ref['accession']+'.fasta').decode()),'fasta')
        start,end=ref['cds_transcript_bounds_0based_halfopen']
        check('reference_slice',dna(transcript.seq)[start:end]==wt)
        gb=SeqIO.read(io.StringIO(z.read(ref['accession']+'.gb').decode()),'genbank')
        cds=[f for f in gb.features if f.type=='CDS' and ref['protein_accession'] in f.qualifiers.get('protein_id',[])]
        check('genbank_cds_annotation',len(cds)==1 and dna(cds[0].extract(gb.seq))==wt)
        protein=str(Seq(wt).translate())
        uniprot=obj('uniprot_'+ref['uniprot']+'.json')
        # API snapshot may wrap a response in result/data; do not guess rows.
        if 'result' in uniprot:
            response=uniprot['result']
            check('uniprot_http_status',response.get('http_status')==200)
            uniprot=json.loads(response['text'])
        check('uniprot_accession',uniprot['primaryAccession']==ref['uniprot'])
        check('uniprot_translation',protein.rstrip('*')==uniprot['sequence']['value'])
        check('fasta_translation',all(len(s)==len(wt) and str(Seq(s).translate())==protein for s in seqs.values()))
        check('wt_in_fasta',list(seqs.values()).count(wt)==1)
        usage=obj('human_codon_usage_parsed.json')
        family_counts={}
        for codon,value in usage.items():
            aa=str(Seq(codon).translate())
            check('codon_identity:'+codon,aa==value['aa'])
            family_counts.setdefault(aa,[]).append(value['count'])
        for codon,value in usage.items():
            counts=family_counts[value['aa']]
            check('codon_weights:'+codon,near(value['fraction'],value['count']/sum(counts)) and near(value['relative_adaptiveness'],value['count']/max(counts)))
        analysis=obj('mrna_analysis.json')
        named={k:dna(v) for k,v in analysis['sequences_dna'].items()}
        check('analysis_sequences_match_fasta',sorted(named.values())==sorted(seqs.values()))
        metrics=rows('mrna_candidate_metrics.csv')
        checks.extend(audit_score_components(metrics,obj('scoring_definitions.json')))
        check('three_unique_candidates',len(metrics)==len({r['candidate'] for r in metrics})==3)
        for row in metrics:
            name=row['candidate'];seq=named[name];codons=[seq[i:i+3] for i in range(0,len(seq)-3,3)]
            third=''.join(c[2] for c in codons)
            gc=lambda s:100*(s.count('G')+s.count('C'))/len(s)
            calculated={'length_nt':len(seq),'global_gc_pct':gc(seq),'gc3_pct':gc(third),
                'gc5_pct':gc(seq[:45]),'cai':math.exp(sum(math.log(usage[c]['relative_adaptiveness']) for c in codons)/len(codons)),
                'rare_codon_count':sum(usage[c]['fraction']<.1 for c in codons),
                'cpg_count':seq.count('CG'),'max_cpg_per_30nt':max(seq[i:i+30].count('CG') for i in range(len(seq)-29))}
            for field,value in calculated.items(): check(name+':'+field,near(value,row[field]),{'recomputed':value,'reported':row[field]})
            check(name+':score_sum',near(sum(float(row[k]) for k in ('score_initiation','score_stability','score_composition','score_cai','score_purity')),row['score']))
            measurements.append({'candidate':name,**calculated,'reported_score':float(row['score'])})
        ranked=sorted(metrics,key=lambda r:float(r['score']),reverse=True)
        check('ranking',all(int(r['rank'])==i for i,r in enumerate(ranked,1)))
        mutations=rows('mrna_rank1_mutations.tsv','\t');rebuilt=list(wt)
        positions=set()
        for row in mutations:
            pos=int(row['Position_AA']);begin=(pos-1)*3
            check('mutation:'+str(pos),pos not in positions and 0<=begin<len(wt)-3 and wt[begin:begin+3]==row['WT_Codon'] and str(Seq(row['OPT_Codon']).translate())==row['Amino_Acid']==str(Seq(row['WT_Codon']).translate()))
            check('mutation_frequency:'+str(pos),near(row['WT_Freq'],usage[row['WT_Codon']]['fraction']) and near(row['OPT_Freq'],usage[row['OPT_Codon']]['fraction']))
            positions.add(pos);rebuilt[begin:begin+3]=row['OPT_Codon']
        check('mutation_log_reconstructs_rank1',''.join(rebuilt)==named[ranked[0]['candidate']])
        structures=obj('rna_structures.json')['rna_structures']
        for seq in named.values():
            records=[r for r in structures if dna(r['sequence'])==seq and r.get('structure_type')=='full']
            check('two_structures:'+hashlib.sha256(seq.encode()).hexdigest()[:12],len(records)==2 and {r['method'] for r in records}=={'viennarna','rnafm'})
            for r in records:
                depth=0;valid=True
                for token in r['structure']:
                    if token=='(':depth+=1
                    elif token==')':depth-=1
                    elif token!='.':valid=False
                    if depth<0:valid=False
                check('structure_integrity:'+r['id'],valid and depth==0 and len(r['structure'])==len(seq) and r['structure'].count('(')==r['base_pairs'])
        tracks=obj('rna_reactivity.json')['predictions']
        check('reactivity_sequence_coverage',sorted(dna(r['sequence']) for r in tracks)==sorted(named.values()))
        for r in tracks:
            for field in ('reactivity_2a3','reactivity_dms'):
                values=r[field]
                check('reactivity:'+r['id']+':'+field,len(values)==len(r['sequence']) and all(math.isfinite(v) for v in values))
    return {'scope':'independent_identity_arithmetic_artifact_audit_not_full_scientific_approval',
        'source_archive_sha256':None if Path(archive).is_dir() else hashlib.sha256(Path(archive).read_bytes()).hexdigest(),
        'source_manifest_sha256':manifest_sha256,
        'status':'PASS' if all(c['status']=='PASS' for c in checks) else 'FAIL',
        'checks':checks,'candidate_measurements':measurements,
        'remaining_review':['full claim-citation consistency','model applicability and biological limits','all template requirements beyond checked numerical contracts']}


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--archive',required=True);parser.add_argument('--output',required=True)
    args=parser.parse_args();out=Path(args.output)
    if out.exists():raise SystemExit('Retain old audit; choose a new output path')
    result=audit(args.archive);out.write_text(json.dumps(result,indent=2))
    print(json.dumps({'status':result['status'],'checks':len(result['checks']),'failures':[c for c in result['checks'] if c['status']!='PASS']},indent=2))
