#!/usr/bin/env python3
"""Independent bounded synonymous-CDS search; no LinearDesign code or calls.

seqfold 0.10.2 (MIT) supplies unmodified RNA folding, not expression prediction.
All codon preferences come from the caller's recorded table. No bundled defaults.
"""
import argparse
import hashlib
import importlib.metadata
import json
import math
import random
import re
import time
from functools import lru_cache
from pathlib import Path

METHOD = 'kumichem_synonymous_search_v1'
_BASES = 'TCAG'
_AA = 'FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG'
CODE = {a+b+c: aa for (a,b,c),aa in zip(((a,b,c) for a in _BASES for b in _BASES for c in _BASES), _AA)}
MOTIFS = ['AATAAA','GAATTC','GGATCC','AAGCTT','CTCGAG','GCGGCCGC','GGTCTC','CGTCTC']
PROFILES = {'structure': (2.0, .5, .2), 'balanced': (1., 1., 1.), 'purity': (.3, 2., 2.)}


def sha(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def normalize(seq):
    seq = seq.upper().replace('U','T')
    if not seq or set(seq)-set('ACGT') or len(seq)%3:
        raise ValueError('wt_cds must contain complete, unambiguous codons')
    return seq


def translate(seq):
    return ''.join(CODE[seq[i:i+3]] for i in range(0,len(seq),3))


def usage_table(data, protein):
    """Derive fractions/relative weights from supplied counts, never guessed CAI."""
    if not isinstance(data,dict) or not data:
        raise ValueError('Supply codon_counts from a documented organism reference')
    counts = {}
    for codon, n in data.items():
        c = codon.upper().replace('U','T')
        if c not in CODE or c in counts or type(n) not in (float,int) or not math.isfinite(n) or n<0:
            raise ValueError('Invalid or duplicate codon/count')
        counts[c] = float(n)
    usage, options = {}, {}
    for aa in sorted(set(protein.rstrip('*'))):
        synonymous = sorted(c for c in CODE if CODE[c]==aa)
        if any(c not in counts for c in synonymous) or sum(counts[c] for c in synonymous)<=0:
            raise ValueError('Provide counts for every synonymous codon of '+aa)
        total, maximum = sum(counts[c] for c in synonymous), max(counts[c] for c in synonymous)
        if not math.isfinite(total):raise ValueError('Codon counts overflow')
        options[aa] = [c for c in synonymous if counts[c]>0]
        for c in synonymous:
            usage[c] = {'aa':aa, 'count':counts[c], 'fraction':counts[c]/total, 'relative_adaptiveness':counts[c]/maximum}
    return usage, options


class Folding:
    def __init__(self, temperature):
        import seqfold
        if importlib.metadata.version('seqfold')!='0.10.2':
            raise ValueError('This method is pinned to seqfold==0.10.2')
        self.engine = seqfold
        self.temperature = temperature
        self.calls = 0
        self.energy = lru_cache(maxsize=8192)(self._energy)

    def _energy(self, dna):
        self.calls += 1
        # Always RNA alphabet, including every window. Permit unfolded state E=0.
        raw = float(self.engine.dg(dna.replace('T','U'), temp=self.temperature))
        if math.isnan(raw) or raw == -math.inf:
            raise ValueError('Invalid folding energy')
        # seqfold can return +inf for a sequence with no possible hairpin.
        return min(0., raw)

    def record(self, dna):
        e = self.energy(dna)
        raw = self.engine.fold(dna.replace('T','U'), temp=self.temperature)
        dots = '.'*len(dna) if e==0 else self.engine.dot_bracket(dna.replace('T','U'), raw)
        if len(dots)!=len(dna) or set(dots)-set('.()'):
            raise ValueError('Folding structure length/alphabet mismatch')
        return {'sequence':dna.replace('T','U'), 'dot_bracket':dots, 'mfe_kcal_mol':e,
                'method':'seqfold_0.10.2_unmodified_RNA', 'temperature_c':self.temperature,
                'unfolded_state_included':True}


def bounds(value, name):
    if not isinstance(value,list) or len(value)!=2 or any(type(x) not in (float,int) or not math.isfinite(x) for x in value) or not 0<=value[0]<=value[1]<=100:
        raise ValueError('Invalid '+name)
    return value


def validate_configuration(configuration, length):
    if not isinstance(configuration,dict):raise ValueError('configuration must be an object')
    cfg = {'seed':17, 'iterations':120, 'profiles':['structure','balanced','purity'],
           'temperature_c':37., 'gc_bounds':[60.,65.], 'gc3_min':75., 'cai_bounds':[.85,.95],
           'initiation_nt':45, 'window_nt':90, 'maximum_windows':4, 'maximum_homopolymer':4,
           'rare_fraction_min':.10}
    unknown = set(configuration)-set(cfg)
    if unknown: raise ValueError('Unknown configuration: '+','.join(sorted(unknown)))
    cfg.update(configuration)
    for k,lo,hi in [('seed',0,2**32-1),('iterations',1,2000),('initiation_nt',3,90),('window_nt',12,180),('maximum_windows',1,12),('maximum_homopolymer',1,20)]:
        if type(cfg[k]) is not int or not lo<=cfg[k]<=hi: raise ValueError('Invalid '+k)
    if not isinstance(cfg['profiles'],list) or not 1<=len(cfg['profiles'])<=10 or any(not isinstance(p,str) or p not in PROFILES for p in cfg['profiles']):
        raise ValueError('Choose 1–10 profiles: structure, balanced, purity')
    bounds(cfg['gc_bounds'],'gc_bounds')
    if not isinstance(cfg['cai_bounds'],list) or len(cfg['cai_bounds'])!=2 or any(type(x) not in (float,int) for x in cfg['cai_bounds']):raise ValueError('Invalid cai_bounds')
    bounds([100*x for x in cfg['cai_bounds']],'cai_bounds')
    for k,lo,hi in [('gc3_min',0,100),('temperature_c',0,80),('rare_fraction_min',0,1)]:
        if type(cfg[k]) not in (int,float) or not math.isfinite(cfg[k]) or not lo<=cfg[k]<=hi: raise ValueError('Invalid '+k)
    # Bound actual work across long CDSs/profiles, independently of response count.
    work = len(cfg['profiles'])*cfg['iterations']*math.ceil(length/900)*cfg['maximum_windows']
    if work>24000: raise ValueError('Search budget too large; reduce iterations/profiles/windows')
    return cfg


def optimize(data):
    started = time.monotonic()
    wt = normalize(data['wt_cds'])
    protein = translate(wt)
    if len(wt)<9 or len(wt)>3000 or not wt.startswith('ATG') or not protein.endswith('*') or '*' in protein[:-1]:
        raise ValueError('Supply a complete 9–3000 nt CDS with ATG start, terminal stop and no internal stop')
    if data.get('protein_sequence') and data['protein_sequence'].upper().rstrip('*')!=protein[:-1]:
        raise ValueError('WT translation differs from protein_sequence')
    source = data.get('codon_usage_source')
    if not isinstance(source,str) or not source.strip():
        raise ValueError('codon_usage_source is required; do not infer an organism table')
    usage, choices = usage_table(data['codon_counts'], protein)
    cfg = validate_configuration(data.get('configuration',{}), len(wt))
    folding = Folding(cfg['temperature_c'])
    motifs = sorted(set(MOTIFS + [m.translate(str.maketrans('ACGT','TGCA'))[::-1] for m in MOTIFS[1:]]))
    width = min(cfg['window_nt'],len(wt)); first = min(cfg['initiation_nt'],len(wt)-3)
    last = len(wt)-width
    starts = sorted(set(round(i*last/max(1,cfg['maximum_windows']-1)) for i in range(cfg['maximum_windows'])))
    # These are sampled, independently folded windows, NEVER a global MFE proxy.
    def metrics(seq, full=False):
        codons = [seq[i:i+3] for i in range(0,len(seq)-3,3)]
        weights = [usage[c]['relative_adaptiveness'] for c in codons]
        cai = math.exp(sum(math.log(x) for x in weights)/len(weights)) if all(weights) else 0.
        energies = [folding.energy(seq[s:s+width]) for s in starts]
        row = {'global_gc_pct':100*sum(c in 'GC' for c in seq)/len(seq),
               'gc3_pct':100*sum(c[2] in 'GC' for c in codons)/len(codons), 'cai':cai,
               'five_prime_mfe':folding.energy(seq[:first]),
               'sampled_window_mean_mfe':sum(energies)/len(energies),
               'rare_codon_count':sum(usage[c]['fraction']<cfg['rare_fraction_min'] for c in codons),
               'forbidden_motif_hits':sum(len(re.findall('(?='+m+')',seq)) for m in motifs),
               'homopolymer_hits':len(re.findall(r'(A{%d,}|C{%d,}|G{%d,}|T{%d,})'%((cfg['maximum_homopolymer']+1,)*4),seq)),
               'splice_proxy_hits':sum(len(re.findall(p,seq)) for p in [r'[AC]AGGT[AG]AGT',r'[CT]{8,}AG'])}
        row['unmet_objectives'] = []
        for ok,label in [(cfg['gc_bounds'][0]<=row['global_gc_pct']<=cfg['gc_bounds'][1],'global_gc'),(row['gc3_pct']>cfg['gc3_min'],'gc3'),(cfg['cai_bounds'][0]<=cai<=cfg['cai_bounds'][1],'cai')]:
            if not ok: row['unmet_objectives'].append(label)
        for key in ['rare_codon_count','forbidden_motif_hits','homopolymer_hits','splice_proxy_hits']:
            if row[key]:row['unmet_objectives'].append(key)
        if full: row['full_structure'] = folding.record(seq)
        return row
    def interval_loss(x,lo,hi):return max(lo-x,0,x-hi)
    def loss(m,profile):
        a,b,c = PROFILES[profile]
        return (a*m['sampled_window_mean_mfe']/width + b*(-m['five_prime_mfe']/first)
                + c*(interval_loss(m['global_gc_pct'],*cfg['gc_bounds'])/100+max(0,cfg['gc3_min']-m['gc3_pct'])/100+interval_loss(m['cai'],*cfg['cai_bounds']))
                + 10*(m['rare_codon_count']+m['forbidden_motif_hits']+m['homopolymer_hits']+m['splice_proxy_hits']))
    candidates = []
    mutable = [i for i in range(1,len(wt)//3-1) if len(choices[protein[i]])>1]
    for n,profile in enumerate(cfg['profiles']):
        rng = random.Random(cfg['seed']+n)
        seq = wt
        best = metrics(seq); value = loss(best,profile); history=[]
        for iteration in range(cfg['iterations']):
            if not mutable:break
            i=rng.choice(mutable); old=seq[i*3:i*3+3]
            new=rng.choice([c for c in choices[protein[i]] if c!=old])
            trial=seq[:i*3]+new+seq[i*3+3:]
            m=metrics(trial); score=loss(m,profile)
            if score<value:
                history.append({'iteration':iteration+1,'codon_position_1based':i+1,'from':old,'to':new,'objective_before':value,'objective_after':score,'sequence_sha256':sha(trial)})
                seq,best,value=trial,m,score
        if translate(seq)!=protein:raise ValueError('Synonymous search changed protein')
        mutations=[]
        for i in range(len(wt)//3-1):
            old,new=wt[i*3:i*3+3],seq[i*3:i*3+3]
            if old!=new: mutations.append({'Position_AA':i+1,'Amino_Acid':protein[i],'WT_Codon':old,'OPT_Codon':new,'WT_Freq':usage[old]['fraction'],'OPT_Freq':usage[new]['fraction']})
        final=metrics(seq,True)
        candidates.append({'id':f'Candidate_{n+1}', 'profile':profile, 'sequence':seq.replace('T','U'), 'sequence_sha256':sha(seq),
                           'translation_verified':True, 'objective_loss':value,'metrics':final,'accepted_changes':history,'mutations':mutations,
                           'objective_met':not final['unmet_objectives']})
    # Profile-specific losses cannot be compared as a common ranking score.
    warnings=['Heuristic local search, not a global optimum or measured expression prediction.',
              'Search objective uses sampled independent-window MFE, not full-CDS MFE; final full folds are separately recomputed.',
              'Unmodified RNA parameters; no m1Psi calibration. Splice patterns are proxies, not a learned splice predictor.',
              'No universal ranking across profiles; rank using declared study criteria and measured final metrics.']
    if len({c['sequence'] for c in candidates})<len(candidates):warnings.append('Some candidates coincide; the requested number of distinct candidates was not achieved.')
    return {'method_id':METHOD,'uses_lineardesign':False,'modified_base_calibration':False,'construct_scope':'CDS only',
            'input_sha256':sha(data),'configuration':cfg,'codon_usage_source':source,'codon_counts_sha256':sha(data['codon_counts']),
            'derived_usage':usage,'protein_sequence':protein[:-1],'wt_cds':wt.replace('T','U'),'wt_metrics':metrics(wt,True),
            'folding':{'engine':'seqfold','version':importlib.metadata.version('seqfold'),'temperature_c':cfg['temperature_c'],
                       'alphabet':'RNA','window_offsets_0based':starts,'window_nt':width,'initiation_nt':first,'energy_unit':'kcal/mol'},
            'objective_definition':{'minimize':'a*mean(window_MFE)/window_nt + b*(-initiation_MFE/initiation_nt) + c*(GC_interval_distance/100 + GC3_shortfall/100 + CAI_interval_distance) + 10*(rare_codons+motifs+homopolymers+splice_proxies)', 'profile_weights':PROFILES},
            'candidates':candidates,'warnings':warnings,'fold_evaluations':folding.calls,'wall_seconds':time.monotonic()-started,
            'optimizer_source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,required=True);args=p.parse_args()
    if args.output.exists():p.error('Output already exists; preserve earlier runs')
    result=optimize(json.loads(args.input.read_text()))
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open('x') as f:json.dump(result,f,indent=2,allow_nan=False);f.write('\n')
    print(json.dumps({'output':str(args.output),'method':METHOD,'candidates':len(result['candidates']),'wall_seconds':result['wall_seconds']}))

if __name__=='__main__':main()
