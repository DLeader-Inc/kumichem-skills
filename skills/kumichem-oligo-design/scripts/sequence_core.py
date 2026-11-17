"""Portable standard-library sequence operations. No model, network or install side effects."""
import argparse
import hashlib
import json
import math
import re
from pathlib import Path

VERSION = 'sequence-core-v1'
NN = {'AA':(-7.9,-22.2),'TT':(-7.9,-22.2),'AT':(-7.2,-20.4),'TA':(-7.2,-21.3),
      'CA':(-8.5,-22.7),'TG':(-8.5,-22.7),'GT':(-8.4,-22.4),'AC':(-8.4,-22.4),
      'CT':(-7.8,-21.0),'AG':(-7.8,-21.0),'GA':(-8.2,-22.2),'TC':(-8.2,-22.2),
      'CG':(-10.6,-27.2),'GC':(-9.8,-24.4),'GG':(-8.0,-19.9),'CC':(-8.0,-19.9)}

def sequence(value, ambiguous=False):
    value=re.sub(r'\s+','',value).upper().replace('U','T')
    if not value or set(value)-set('ACGTN' if ambiguous else 'ACGT'):raise ValueError('Provide an unambiguous nucleotide sequence (reference N is allowed)')
    return value

def reverse_complement(value):
    return value.translate(str.maketrans('ACGTN','TGCAN'))[::-1]

def qc(value):
    s=sequence(value)
    return {'sequence_5to3':s,'length':len(s),'gc_percent':100*(s.count('G')+s.count('C'))/len(s),
            'maximum_homopolymer':max(len(x.group()) for x in re.finditer(r'(.)\1*',s)),
            'cpg_count':sum(s[i:i+2]=='CG' for i in range(len(s)-1))}

def tm_dna_nn(s,sodium_mM=1000,strand_nM=1000):
    s=sequence(s)
    if len(s)<2 or not math.isfinite(sodium_mM) or not math.isfinite(strand_nM) or sodium_mM<=0 or strand_nM<=0:raise ValueError('Tm needs length >=2 and positive salt/strand concentration')
    dh=sum(NN[s[i:i+2]][0] for i in range(len(s)-1))
    ds=sum(NN[s[i:i+2]][1] for i in range(len(s)-1))
    for base in (s[0],s[-1]):
        h,e=(2.3,4.1) if base in 'AT' else (0.1,-2.8);dh+=h;ds+=e
    symmetric=s==reverse_complement(s)
    if symmetric:ds-=1.4
    tm=1000*dh/(ds+1.987*math.log(strand_nM*1e-9/(1 if symmetric else 4)))-273.15+16.6*math.log10(sodium_mM/1000)
    return {'tm_c':tm,'delta_h_kcal_mol':dh,'delta_s_cal_mol_k':ds,'self_complementary':symmetric,
            'sodium_mM':sodium_mM,'strand_nM':strand_nM,'method':'SantaLucia1998_DNA_DNA_NN_monovalent_salt',
            'scope':'Unmodified DNA/DNA only; not RNA/RNA, DNA/RNA, LNA, MOE, PS or mixed gapmer Tm',
            'source':'doi:10.1073/pnas.95.4.1460'}

def design(row):
    s=sequence(row['sequence']);mode=row.get('operation','qc');out=qc(s)
    if mode=='tm_dna_nn':out.update(tm_dna_nn(s,row.get('sodium_mM',1000),row.get('strand_nM',1000)))
    elif mode=='gapmer':
        left,right=row.get('left_wing',3),row.get('right_wing',3);gap=len(s)-left-right
        if min(left,right,gap)<1:raise ValueError('Wings and DNA gap must be positive and fit sequence length')
        sugar=row.get('wing_sugar','LNA');link=row.get('backbone','PS')
        if sugar not in ('LNA','MOE','CET','OME') or link not in ('PS','PO'):raise ValueError('Unsupported planning chemistry')
        out.update(sugar_mods=[sugar]*left+['DNA']*gap+[sugar]*right,backbone_mods=[link]*(len(s)-1),dna_gap_length=gap,
                   interpretation='Chemical representation only. Gap length and model applicability need study-specific review.')
    elif mode=='sirna':
        guide=reverse_complement(s);pattern=row.get('sirna_pattern','unmodified');overhang=row.get('overhang','dTdT')
        if pattern not in ('unmodified','alternating_ome_2f'):raise ValueError('Unknown siRNA chemistry recipe')
        strands={}
        for label,bases in [('passenger',s),('guide',guide)]:
            sugars=['RNA']*len(bases) if pattern=='unmodified' else [('2OME' if i%2==0 else '2F') for i in range(len(bases))]
            strands[label]={'sequence_5to3':bases.replace('T','U'),'core_sugar_mods':sugars,'overhang_3prime':overhang,
                            'core_backbone_mods':['PS' if pattern!='unmodified' and (i<2 or i>=len(bases)-3) else 'PO' for i in range(len(bases)-1)]}
        if row.get('galnac',False):strands['passenger']['conjugate']={'name':'triantennary_GalNAc','attachment':'3prime','linker':'not_specified'}
        start,end=row.get('seed_start',2),row.get('seed_end',8)
        if not 1<=start<=end<=len(guide) or not 6<=end-start+1<=9:raise ValueError('Seed must be a 6–9 nt segment inside the guide, using 1-based inclusive coordinates')
        out.update(strands=strands,seed_5to3=guide[start-1:end].replace('T','U'),seed_coordinates_1based=[start,end],
                   interpretation='Illustrative chemistry plan, not validated potency, delivery or safety. Overhang chemistry is separate from core arrays.')
    elif mode=='generate':
        n=row.get('length',20);limit=row.get('candidate_count',100)
        if not 6<=n<=100 or not 1<=limit<=500:raise ValueError('Invalid candidate length or budget')
        out['candidates']=[{'id':f'candidate_{i+1}','start_0based':i,'end_0based':i+n,**qc(reverse_complement(s[i:i+n]))} for i in range(min(max(0,len(s)-n+1),limit))]
        out['enumeration']='first windows in transcript order; no activity or specificity ranking'
    elif mode!='qc':raise ValueError('Unknown sequence operation')
    return {'id':row['id'],'status':'completed','method_version':VERSION,**out}

def read_fasta(path):
    rows=[];current=None
    for line in Path(path).read_text().splitlines():
        if line.startswith('>'):
            current={'id':line[1:].split()[0],'sequence':''};rows.append(current)
        elif line.strip():
            if current is None:raise ValueError('FASTA sequence before header')
            current['sequence']+=line.strip()
    if not rows:raise ValueError('Empty FASTA')
    return rows

def scan(items,references,mode='contiguous',minimum_match=12,intended_accessions=(),detail_limit=0):
    if mode not in ('contiguous','seed'):raise ValueError('Unknown matching method')
    refs=[{**r,'sequence':sequence(r['sequence'],True)} for r in references]
    if len({r['id'] for r in refs})!=len(refs):raise ValueError('Reference IDs must be unique')
    if not items or len(items)>100 or not refs or sum(len(r['sequence']) for r in refs)>2_000_000:raise ValueError('Local scan budget exceeded; split supplied-reference work into bounded batches')
    if not 0<=detail_limit<=100:raise ValueError('Detail limit must be between zero and 100')
    work=sum(len(r['sequence']) for r in refs)*sum(1 if mode=='seed' else max(0,len(i['sequence'])-minimum_match+1)*(max(0,len(i['sequence'])-minimum_match+1)+1)//2 for i in items)
    if work>500_000_000:raise ValueError('Scan work budget exceeded; split the batch or reduce supplied references')
    source_hash=hashlib.sha256(json.dumps(refs,sort_keys=True).encode()).hexdigest();rows=[]
    for item in items:
        query=sequence(item['sequence']);target=reverse_complement(query)
        k=len(query) if mode=='seed' else minimum_match
        if not 1<=k<=len(query) or (mode=='seed' and not 6<=k<=9):raise ValueError('Invalid match length')
        reference_hits=site_hits=longest=0;details=[];ambiguous_bases=0
        for ref in refs:
            if ref['id'] in intended_accessions:continue
            r=ref['sequence'];ambiguous_bases+=r.count('N');sites={};best=0
            # Query substrings are deduplicated; count maximal intervals in each reference.
            for length in range(len(query),k-1,-1):
                for part in {target[start:start+length] for start in range(len(query)-length+1)}:
                    pos=r.find(part)
                    while pos>=0:
                        end=pos+length
                        sites[pos]=max(sites.get(pos,0),end)
                        best=max(best,length);pos=r.find(part,pos+1)
            maximal={};furthest=-1
            for a,b in sorted(sites.items()):
                if b>furthest:maximal[(a,b)]=b-a;furthest=b
            sites=maximal
            if sites:
                reference_hits+=1;site_hits+=len(sites);longest=max(longest,best)
                if detail_limit:
                    for (a,b),length in sorted(sites.items()):
                        if len(details)<detail_limit:details.append({'reference_id':ref['id'],'start_0based':a,'end_0based':b,'match_length':length})
        row={'id':item['id'],'match_count':site_hits,'transcripts_hit':reference_hits,'longest_contiguous_match':longest,
             'count_unit':'maximal_reference_intervals_per_transcript','reference_sha256':source_hash,
             'reference_records':len(refs),'excluded_accessions':sorted(intended_accessions),
             'method':mode+'_exact_complementarity_v1','minimum_match':k,'reference_N_bases':ambiguous_bases,
             'interpretation':'Potential sequence complementarity, not experimental off-target activity; N bases do not establish clearance.'}
        if detail_limit:row.update(details=details,details_truncated=site_hits>len(details))
        rows.append(row)
    return {'results':rows,'reference_scope':'supplied_FASTA','aggregation_complete':True}

def main():
    p=argparse.ArgumentParser();p.add_argument('operation',choices=['design','scan']);p.add_argument('--input',required=True);p.add_argument('--output',required=True);p.add_argument('--fasta');a=p.parse_args()
    data=json.loads(Path(a.input).read_text())
    if a.operation=='design':out={'results':[design(r) for r in data['items']]}
    else:
        if data.pop('database','supplied')!='supplied':raise ValueError('Local helper accepts only supplied FASTA references')
        if a.fasta:data['references']=read_fasta(a.fasta)
        out=scan(**data)
    target=Path(a.output)
    with target.open('x') as f:json.dump(out,f,indent=2)

if __name__=='__main__':main()
