"""Bounded public genetics API clients, portable using only Python's standard library."""
import argparse
import hashlib
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

GWAS='https://www.ebi.ac.uk/gwas/rest/api/v2/'
GNOMAD='https://gnomad.broadinstitute.org/api'
GENE_QUERY='''query GeneConstraint($symbol:String!, $genome:ReferenceGenomeId!) {
 gene(gene_symbol:$symbol, reference_genome:$genome) {
 gene_id symbol name chrom start stop canonical_transcript_id
 gnomad_constraint { exp_lof obs_lof oe_lof oe_lof_lower oe_lof_upper pLI oe_mis oe_mis_upper mis_z lof_z syn_z }
 }}'''

def fetch(url,body=None):
    data=None if body is None else json.dumps(body).encode()
    request=urllib.request.Request(url,data=data,headers={'User-Agent':'KumiChem-genetics/1','Accept':'application/json',**({'Content-Type':'application/json'} if data else {})})
    for attempt in range(2):
        try:
            with urllib.request.urlopen(request,timeout=15) as r:
                raw=r.read(4_000_001)
                if len(raw)>4_000_000:raise ValueError('Public API page exceeds bounded response size')
                return json.loads(raw)
        except urllib.error.HTTPError as e:
            if attempt==0 and (e.code==429 or e.code>=500):time.sleep(1);continue
            raise RuntimeError(f'Public database HTTP {e.code}; no absence inference') from None
        except (urllib.error.URLError,TimeoutError):
            if attempt==0:time.sleep(1);continue
            raise RuntimeError('Public database request failed; no absence inference') from None

def gwas(row,transport=fetch):
    resource=row.get('resource','associations');allowed={'associations'}
    if resource not in allowed:raise ValueError('Unsupported GWAS resource')
    filters=row.get('filters',{})
    permitted={'mapped_gene','rs_id','efo_trait','extended_geneset','include_child_traits'}
    if not filters or set(filters)-permitted or not any(k not in {'extended_geneset','include_child_traits'} for k in filters):raise ValueError('Provide explicit supported GWAS filters; unrestricted catalogue export is not allowed')
    maximum=row.get('max_records',100);pages=row.get('max_pages',5)
    if not 1<=maximum<=1000 or not 1<=pages<=20:raise ValueError('GWAS retrieval budget exceeded')
    rows=[];requests=[];total=None;complete=False
    for page in range(pages):
        params={k:str(v).lower() if isinstance(v,bool) else str(v) for k,v in filters.items()}
        params.update(size=min(100,maximum),page=page)
        url=GWAS+resource+'?'+urllib.parse.urlencode(params);body=transport(url)
        embedded=body.get('_embedded',{});values=embedded.get(resource,[])
        if not isinstance(values,list) or 'page' not in body:raise ValueError('Unexpected GWAS response schema')
        metadata=body['page'];total=metadata.get('totalElements')
        if not isinstance(total,int) or total<0:raise ValueError('GWAS total count missing')
        gene=filters.get('mapped_gene')
        if gene and resource=='associations' and any(gene.upper() not in [str(g).upper() for g in x.get('mapped_genes',[])] for x in values):
            raise ValueError('GWAS returned records inconsistent with the requested gene filter')
        rows.extend(values[:maximum-len(rows)]);requests.append({'url':url,'response_sha256':hashlib.sha256(json.dumps(body,sort_keys=True).encode()).hexdigest()})
        complete=len(rows)>=total
        if complete or len(rows)>=maximum:break
    return {'id':row['id'],'status':'completed_empty' if total==0 else 'completed','source':'GWAS Catalog REST v2',
            'filters':filters,'total_matches':total,'returned_records':len(rows),'retrieval_complete':complete,
            'records':rows,'requests':requests,'interpretation':'Mapped genes are positional annotations, not proof of causal genes or safety. Counts are associations, not independent patients.'}

def gnomad(row,transport=fetch):
    gene=row['gene'].upper();genome=row.get('reference_genome','GRCh38')
    if genome not in ('GRCh37','GRCh38') or not gene or len(gene)>80:raise ValueError('Invalid gene/reference')
    request={'query':GENE_QUERY,'variables':{'symbol':gene,'genome':genome}};body=transport(GNOMAD,request)
    base={'id':row['id'],'source':'gnomAD public gene constraint','gene':gene,'reference_genome':genome,
          'query_sha256':hashlib.sha256(json.dumps(request,sort_keys=True).encode()).hexdigest(),
          'interpretation':'Gene constraint is population genetic evidence, not drug safety or a variant-frequency assay. Missing constraint is not tolerance.'}
    if body.get('errors'):return {**base,'status':'graphql_error','errors':body['errors'],'evidence_available':False}
    if not isinstance(body.get('data'),dict) or 'gene' not in body['data']:raise ValueError('gnomAD gene response missing')
    value=body['data']['gene']
    if value is None:return {**base,'status':'completed_empty','evidence_available':False}
    constraint=value.get('gnomad_constraint')
    return {**base,'status':'completed','evidence_available':constraint is not None,'gene_record':value,
            'constraint':constraint,'loeuf':constraint.get('oe_lof_upper') if constraint else None,
            'dataset_note':'Constraint release follows gnomAD public gene schema; do not label this as a caller-selected variant dataset.'}

def batch(name,items):
    f={'gwas_catalog':gwas,'gnomad':gnomad}[name];rows=[]
    for row in items:
        try:rows.append(f(row))
        except (RuntimeError,ValueError) as e:rows.append({'id':row['id'],'status':'request_failed','evidence_available':False,'error':str(e)})
    return {'results':rows}

def main():
    p=argparse.ArgumentParser();p.add_argument('tool',choices=['gwas_catalog','gnomad']);p.add_argument('--input',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    data=json.loads(Path(a.input).read_text());out=batch(a.tool,data['items'])
    with Path(a.output).open('x') as f:json.dump(out,f,indent=2)

if __name__=='__main__':main()
