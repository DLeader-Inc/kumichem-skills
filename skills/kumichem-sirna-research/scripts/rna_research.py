#!/usr/bin/env python3
"""Local, composable scientific helpers. No remote calls, Agent loop or cloud storage.

Coordinates are zero-based half-open. Models and ranking policies are explicit inputs.
"""
import argparse,csv,hashlib,json,math,re,random
from pathlib import Path

BASES='TCAG'
AAS='FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG'
CODONS={a+b+c:aa for (a,b,c),aa in zip(((a,b,c) for a in BASES for b in BASES for c in BASES),AAS)}
MOTIFS={'polyA':'AATAAA','EcoRI':'GAATTC','BamHI':'GGATCC','HindIII':'AAGCTT','XhoI':'CTCGAG','NotI':'GCGGCCGC','BsaI':'GGTCTC','BsmBI':'CGTCTC'}

def sha(value):return hashlib.sha256(value.encode() if isinstance(value,str) else json.dumps(value,sort_keys=True).encode()).hexdigest()
def sequence(s):
 s=''.join(s.split()).upper().replace('T','U')
 if not s or set(s)-set('ACGU'):raise ValueError('An unambiguous nucleotide sequence is required')
 return s

def reverse_complement(s):return sequence(s).translate(str.maketrans('ACGU','UGCA'))[::-1]
def gc(s):return 100*sum(c in 'GC' for c in s)/len(s)
def translate(s):
 s=sequence(s).replace('U','T')
 if len(s)%3:raise ValueError('CDS length is not divisible by3')
 return ''.join(CODONS[s[i:i+3]] for i in range(0,len(s),3))

def check_structure(seq,record):
 seq=sequence(seq);dots=record.get('dot_bracket',record.get('structure',''))
 if sequence(record['sequence'])!=seq or len(dots)!=len(seq) or set(dots)-set('.()'):raise ValueError('Structure sequence/length/alphabet differs')
 stack=[];pairs={}
 for i,c in enumerate(dots):
  if c=='(':stack.append(i)
  elif c==')':
   if not stack:raise ValueError('Unbalanced dot-bracket')
   j=stack.pop();pairs[i]=j;pairs[j]=i
 if stack:raise ValueError('Unbalanced dot-bracket')
 return dots,pairs

def slice_structure(record,start,end,candidate_start,candidate_end,candidate_idx):
 dots,pairs=check_structure(record['sequence'],record)
 offset=record.get('region_start',0)
 if not offset<=start<=candidate_start<candidate_end<=end<=offset+len(dots):raise ValueError('Display/candidate bounds do not fit prediction')
 lo,hi=start-offset,end-offset
 cropped=''.join('.' if i in pairs and not lo<=pairs[i]<hi else dots[i] for i in range(lo,hi))
 result={'sequence':sequence(record['sequence'])[lo:hi],'dot_bracket':cropped,'method':record['method'],
  'region_start':start,'region_end':end,'candidate_start':candidate_start,'candidate_end':candidate_end,
  'candidate_idx':candidate_idx,'coordinate_system':'zero-based half-open','source_sha256':sha(record),
  'boundary_pairs_removed':sum(i in pairs and not lo<=pairs[i]<hi for i in range(lo,hi))}
 check_structure(result['sequence'],result)
 return result

def duplex(target,start,length=19,overhang='dTdT',gc_bounds=(30,50),seed_gc_bounds=(30,50),excluded_motifs=('UGU','UGUGU'),maximum_homopolymer=3):
 target=sequence(target)
 if type(start)is not int or type(length)is not int or not 16<=length<=20 or not 0<=start<start+length<=len(target):raise ValueError('Invalid siRNA binding coordinates/length')
 if overhang not in ['dTdT','UU']:raise ValueError('Unsupported overhang')
 sense=target[start:start+length];guide=reverse_complement(sense);seed=guide[1:8]
 for bounds in (gc_bounds,seed_gc_bounds):
  if len(bounds)!=2 or not 0<=bounds[0]<=bounds[1]<=100:raise ValueError('Invalid GC bounds')
 if type(maximum_homopolymer)is not int or maximum_homopolymer<1:raise ValueError('Invalid homopolymer threshold')
 motifs=[name+':'+sequence(m) for name,s in [('guide',guide),('passenger',sense)] for m in excluded_motifs if sequence(m) in s]
 homopolymer=max(len(m.group()) for s in (sense,guide) for m in re.finditer(r'([ACGU])\1*',s))
 # Keep this historical transparent terminal proxy separate from physical duplex energies.
 delta=sum(c in 'GC' for c in sense[:4])-sum(c in 'GC' for c in guide[:4])
 checks={'overall_gc':gc_bounds[0]<=gc(sense)<=gc_bounds[1],'seed_gc':seed_gc_bounds[0]<=gc(seed)<=seed_gc_bounds[1],'immune_motif':not motifs,'homopolymer':homopolymer<=maximum_homopolymer,'terminal_gc_proxy':delta>0}
 return {'start':start,'end':start+length,'length':length,'sense_sequence_5to3':sense,'antisense_sequence_5to3':guide,
  'seed_sequence_5to3':seed,'gc_percent':gc(sense),'seed_gc_percent':gc(seed),'immune_motifs':motifs,
  'max_homopolymer':homopolymer,'terminal_gc_difference':delta,'sequence_checks':checks,'sequence_filter_pass':all(checks.values()),
  'sense_synthesis_5to3':sense+'-'+overhang,'antisense_synthesis_5to3':guide+'-'+overhang,
  'asymmetry_method':'terminal4 GC-count proxy; not thermodynamic DeltaG',
  'cleavage_bond_after_target_position_1based':start+length-10,
  'duplex_display':'5′ '+sense+' 3′\n3′ '+guide[::-1]+' 5′','coordinate_system':'zero-based half-open'}

def generate_sirna(data):
 target=sequence(data['target_rna']);cfg=data['configuration'];accession=cfg['accession']
 constraints=data.get('validated_candidate_constraints',[])
 if constraints:
  gate=data.get('annotation_gate',{})
  if gate.get('candidate_constraints')!=constraints or gate.get('target_accession')!=accession or gate.get('target_length')!=len(target):raise ValueError('Constraints must exactly match the target annotation validator output')
  if any(c.get('ranking_effect')!='allowed' for c in constraints):raise ValueError('Unvalidated annotation constraint')
 avoid=[(c['mapped_start'],c['mapped_end']) for c in constraints if c.get('annotation_role') in ['avoid','exclude']]
 if not re.search(r'\.\d+$',accession):raise ValueError('Pin a versioned accession')
 lengths=cfg.get('lengths',[16,17,18,19,20]);count=cfg.get('candidate_count',100);bins=cfg.get('coverage_bins',5)
 if any(type(x)is not int or not 16<=x<=20 for x in lengths) or len(set(lengths))!=len(lengths) or not 1<=count<=10000 or not 1<=bins<=50:raise ValueError('Invalid candidate generation parameters')
 structures=data.get('structures',{})
 checked={method:check_structure(target,r)[0] for method,r in structures.items()}
 allrows=[]
 for length in lengths:
  for start in range(len(target)-length+1):
   if any(start<b and start+length>a for a,b in avoid):continue
   row=duplex(target,start,length,cfg.get('overhang','dTdT'),cfg.get('gc_bounds',(30,50)),cfg.get('seed_gc_bounds',(30,50)),cfg.get('excluded_motifs',('UGU','UGUGU')),cfg.get('maximum_homopolymer',3))
   row.update(id=f'S{start:06d}_L{length}',coverage_bin=min(bins-1,start*bins//len(target)))
   for method,dots in checked.items():row[method+'_unpaired_fraction']=dots[start:start+length].count('.')/length
   # Purely declared priority, never calibrated efficacy or canonical Reynolds.
   row['ranking_key']=[-int(row['sequence_filter_pass']),abs(length-cfg.get('preferred_length',19)),abs(row['gc_percent']-40),start]
   allrows.append(row)
 if data.get('frozen_universe') is not None:
  by={(r['start'],r['length']):r for r in allrows};pool=[]
  for old in data['frozen_universe']:
   row=dict(by[(int(old['start']),int(old['length']))]);row['id']=old['id'];pool.append(row)
 else:
  strata=[[r for r in allrows if r['length']==l and r['coverage_bin']==b] for l in lengths for b in range(bins)]
  for group in strata:group.sort(key=lambda r:r['ranking_key'])
  pool=[]
  while len(pool)<count and any(strata):
   for group in strata:
    if group and len(pool)<count:pool.append(group.pop(0))
 return {'candidates':pool,'exhaustive_windows':len(allrows),'requested_candidates':count,'actual_candidates':len(pool),
  'configuration':cfg,'target_sha256':sha(target),'method':'portable_sirna_rules_v1',
  'ranking_definition':'sequence checks, preferred length, GC proximity40, start; round-robin length/position sampling; no learned activity',
  'annotation_constraints_consumed':data.get('validated_candidate_constraints',[])}

def fold(s):
 import RNA
 return float(RNA.fold(sequence(s))[1])

def mrna_metrics(seq,usage,global_fold=True):
 seq=sequence(seq).replace('U','T');protein=translate(seq)
 if '*' in protein[:-1]:raise ValueError('Internal stop codon')
 codons=[seq[i:i+3] for i in range(0,len(seq),3) if CODONS[seq[i:i+3]]!='*']
 for c in codons:
  if c not in usage or usage[c]['aa']!=CODONS[c] or not 0<usage[c]['relative_adaptiveness']<=1 or not 0<=usage[c]['fraction']<=1:raise ValueError('Invalid or incomplete organism codon usage')
 motifs=set(MOTIFS.values())|{reverse_complement(m).replace('U','T') for k,m in MOTIFS.items() if k!='polyA'}
 hits=[{'motif':m,'start':a.start()} for m in sorted(motifs) for a in re.finditer('(?='+m+')',seq)]
 hom=[{'start':m.start(),'sequence':m.group()} for m in re.finditer(r'A{5,}|T{5,}|G{5,}|C{5,}',seq)]
 splice=[{'start':m.start(),'sequence':m.group()} for pat in [r'[AC]AGGT[AG]AGT',r'[CT]{8,}AG'] for m in re.finditer(pat,seq)]
 return {'length_nt':len(seq),'global_gc_pct':gc(seq),'gc3_pct':gc(''.join(c[2] for c in codons)),
  'gc5_pct':gc(seq[:45]),'cai':math.exp(sum(math.log(usage[c]['relative_adaptiveness']) for c in codons)/len(codons)),
  'five_prime_mfe':fold(seq[:45]),**({'global_mfe':fold(seq)} if global_fold else {}),'rare_codon_count':sum(usage[c]['fraction']<.10 for c in codons),
  'forbidden_motif_hits':len(hits),'homopolymer_hits':len(hom),'splice_proxy_hits':len(splice),
  'cpg_count':seq.count('CG'),'max_cpg_per_30nt':max(seq[i:i+30].count('CG') for i in range(max(1,len(seq)-29))),
  'motif_details':hits,'homopolymer_details':hom,'splice_proxy_details':splice}

def sirna_thermodynamics(target,start,length=19):
 import RNA
 row=duplex(target,start,length)
 sense=row['sense_sequence_5to3'];guide=row['antisense_sequence_5to3']
 a=float(RNA.duplexfold(sense[:5],reverse_complement(sense[:5])).energy)
 b=float(RNA.duplexfold(guide[:5],reverse_complement(guide[:5])).energy)
 return {'sense_5prime_dg_kcal_mol':a,'guide_5prime_dg_kcal_mol':b,'terminal_delta_dg_kcal_mol':b-a,
  'thermodynamic_asymmetry_pass':b>a,'method':'ViennaRNA duplexfold paired first5 bases at default conditions; not terminal4-GC proxy'}

def folding_profile(seq,window=30,step=1):
 seq=sequence(seq)
 if not 1<=window<=len(seq) or step<1:raise ValueError('Invalid profile window/step')
 return [{'start':i,'end':i+window,'gc_percent':gc(seq[i:i+window]),'mfe_kcal_mol':fold(seq[i:i+window])} for i in range(0,len(seq)-window+1,step)]

def repair_mrna(wt,seed,usage,random_seed,iterations=9000,objective='structure'):
 # Frozen baseline stochastic repair, parameterized for new targets. Actual45nt folding feedback on each proposal.
 wt=sequence(wt).replace('U','T');seed=sequence(seed).replace('U','T')
 protein=translate(wt).rstrip('*')
 if translate(seed).rstrip('*')!=protein:raise ValueError('Seed translation differs from reference')
 if not 0<=iterations<=100000 or objective not in ['structure','balanced','purity']:raise ValueError('Invalid repair budget/objective')
 stop=wt[-3:] if translate(wt).endswith('*') else ''
 seed=seed[:len(protein)*3];s=seed+stop
 allowed={aa:[c for c,u in usage.items() if u['aa']==aa and u['fraction']>=.10] for aa in set(protein)}
 if any(not opts for opts in allowed.values()):raise ValueError('No supported codon for an amino acid')
 def outside(x,lo,hi):return max(lo-x,0,x-hi)
 def penalty(m):
  return (150*(m['rare_codon_count']+m['forbidden_motif_hits']+m['homopolymer_hits']+m['splice_proxy_hits'])
   +40*outside(m['global_gc_pct'],60,65)+20*max(76-m['gc3_pct'],0)+1500*outside(m['cai'],.85,.95)
   +10*outside(m['gc5_pct'],45,55)+15*max(-4-m['five_prime_mfe'],0)+25*max(m['max_cpg_per_30nt']-3,0))
 cs=[s[i:i+3] for i in range(0,len(protein)*3,3)];history=[]
 for i,aa in enumerate(protein):
  if cs[i] not in allowed[aa]:
   previous=cs[i];cs[i]=max(allowed[aa],key=lambda c:usage[c]['relative_adaptiveness'])
   history.append({'phase':'rare_codon','position_aa':i+1,'from':previous,'to':cs[i]})
 s=''.join(cs)+stop;rng=random.Random(random_seed);m=mrna_metrics(s,usage,False);p=penalty(m);best=(p,s);feasible={}
 for it in range(iterations):
  pos=rng.randrange(len(protein));c=rng.choice(allowed[protein[pos]]);t=s[:pos*3]+c+s[pos*3+3:]
  if t==s:continue
  mt=mrna_metrics(t,usage,False);pt=penalty(mt);temperature=max(.25,8*(1-it/max(1,iterations)))
  if pt<p or rng.random()<math.exp(min(0,(p-pt)/temperature)):
   history.append({'phase':'anneal','iteration':it,'position_aa':pos+1,'from':s[pos*3:pos*3+3],'to':c,'penalty':pt,'five_prime_mfe':mt['five_prime_mfe']})
   s,m,p=t,mt,pt
  if p<best[0]:best=(p,s)
  if p==0 and it%20==0:feasible[s]=m
 if not feasible:feasible[best[1]]=mrna_metrics(best[1],usage,False)
 evaluated=[]
 for t in list(feasible)[-80:]:
  mm=mrna_metrics(t,usage)
  value=mm['global_mfe'] if objective=='structure' else 4*abs(mm['cai']-.90)-2*mm['five_prime_mfe']+.03*mm['global_mfe'] if objective=='balanced' else 3*mm['cpg_count']+50*(mm['splice_proxy_hits']+mm['forbidden_motif_hits'])+abs(mm['cai']-.93)
  evaluated.append((penalty(mm),value,t,mm))
 selected=min(evaluated,key=lambda x:(x[0],x[1]))
 assert translate(selected[2])==translate(wt)
 return {'sequence':selected[2],'metrics':selected[3],'penalty':selected[0],'seed_sha256':sha(seed),'wt_sha256':sha(wt),
  'random_seed':random_seed,'iterations':iterations,'objective':objective,'selection_pool':len(evaluated),'accepted_mutation_history':history,
  'stop_restoration':stop,'method':'bound_hepo_synonymous_repair_v1','folding_feedback':'real ViennaRNA first45nt on each proposal; full fold for evaluated finalists'}

def score_mrna(rows,definitions):
 # Explicit historical contract only. Host-defined alternate methods need separate review.
 if definitions.get('method')!='bound_hepo_engineering_v1':raise ValueError('Unknown score method; do not change weights to satisfy validation')
 energies=[r['global_mfe'] for r in rows]
 if not energies or max(energies)==min(energies):raise ValueError('Candidate-relative stability score is undefined for tied energies')
 clip=lambda x:max(0,min(1,x))
 out=[]
 for row in rows:
  r=dict(row)
  r.update(score_initiation=20*clip((r['five_prime_mfe']+15)/15)+10*clip(1-abs(r['gc5_pct']-50)/15),
   score_stability=25*(max(energies)-r['global_mfe'])/(max(energies)-min(energies)),
   score_composition=10*int(60<=r['global_gc_pct']<=65)+10*int(r['gc3_pct']>75),
   score_cai=15*clip(1-abs(r['cai']-.9)/.1),
   score_purity=2*sum(r[k]==0 for k in ['rare_codon_count','forbidden_motif_hits','homopolymer_hits','splice_proxy_hits'])+2*int(r['max_cpg_per_30nt']<=3))
  r['score']=max(1,min(100,sum(r[k] for k in ['score_initiation','score_stability','score_composition','score_cai','score_purity'])))
  out.append(r)
 return sorted(out,key=lambda r:(-r['score'],r['candidate']))

def mutation_log(wt,optimized,usage):
 wt=sequence(wt).replace('U','T');optimized=sequence(optimized).replace('U','T')
 if len(wt)!=len(optimized) or translate(wt)!=translate(optimized):raise ValueError('Optimized CDS is not synonymous with reference')
 rows=[]
 for i in range(0,len(wt),3):
  a,b=wt[i:i+3],optimized[i:i+3]
  if a!=b:rows.append({'Position_AA':i//3+1,'Amino_Acid':CODONS[a],'WT_Codon':a,'OPT_Codon':b,'WT_Freq':usage[a]['fraction'],'OPT_Freq':usage[b]['fraction']})
 return rows

def compare_replay(current,baseline,fields):
 before={str(r['id']):r for r in baseline};after={str(r['id']):r for r in current};diff=[]
 for id in sorted(set(before)|set(after)):
  if id not in before or id not in after:diff.append({'id':id,'field':'presence','before':id in before,'after':id in after});continue
  for field in fields:
   a,b=before[id].get(field),after[id].get(field)
   same=math.isclose(a,b,rel_tol=1e-6,abs_tol=1e-5) if type(a) in (int,float) and type(b) in (int,float) else a==b
   if not same:diff.append({'id':id,'field':field,'before':a,'after':b})
 return {'status':'matched' if not diff else 'differences','differences':diff,'comparison_fields':fields,'biological_validation':False}

def validate_files(root,manifest):
 root=Path(root).resolve();issues=[]
 for row in manifest['artifacts']:
  p=(root/row['path']).resolve()
  if not p.is_relative_to(root) or not p.is_file():issues.append({'path':row['path'],'issue':'missing_or_outside_run'});continue
  if row.get('sha256') and hashlib.sha256(p.read_bytes()).hexdigest()!=row['sha256']:issues.append({'path':row['path'],'issue':'hash_changed'})
 return {'status':'passed' if not issues else 'failed','issues':issues,'scientific_validation':False}

def main():
 p=argparse.ArgumentParser();p.add_argument('command',choices=['sirna','duplex','thermodynamics','slice','mrna','repair-mrna','profile','mutations','compare','validate']);p.add_argument('--input',required=True);p.add_argument('--output',required=True);a=p.parse_args();d=json.loads(Path(a.input).read_text())
 result={'sirna':lambda:generate_sirna(d),'duplex':lambda:duplex(**d),'slice':lambda:slice_structure(**d),
  'thermodynamics':lambda:sirna_thermodynamics(**d),'repair-mrna':lambda:repair_mrna(**d),'profile':lambda:folding_profile(**d),'mrna':lambda:mrna_metrics(d['sequence'],d['usage']),'mutations':lambda:mutation_log(d['wt'],d['optimized'],d['usage']),
  'compare':lambda:compare_replay(**d),'validate':lambda:validate_files(d['root'],d['manifest'])}[a.command]()
 Path(a.output).write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
if __name__=='__main__':main()
