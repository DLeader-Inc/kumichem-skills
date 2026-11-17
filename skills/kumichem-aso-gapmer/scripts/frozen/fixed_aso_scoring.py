from __future__ import annotations
import copy, hashlib, json, math, re
from pathlib import Path
from typing import Any
from .workflow_diagnostics import numeric
CONTRACT='archived_aso_screening_normalization_v1'

COMPONENTS={'accessibility':30,'specificity':25,'conservation':20,'thermo':15,'target_quality':10}

DEFINITIONS={
    'accessibility':'30 * full-transcript ViennaRNA unpaired fraction in the binding interval',
    'specificity':'0 provisional earned points; retained reference offset, not a pass/fail measurement',
    'conservation':'0 provisional earned points; no verified mapped conservation used in this reference contract',
    'thermo':'15 * max(0, 1 - distance(Tm, [60,75]) / 20); archived uncalibrated soft normalization',
    'target_quality':'10 if 40 <= GC_percent <= 60 else 0',
    'bonus':'1.5 if unpaired_fraction >= 0.8; no functional/conservation bonus',
    'penalties':'-3 once for GGG or TTTT; -1 once for CpG present; -4 once for any retained immune_motifs flag',
    'hard_tier1':'40 <= GC_percent <= 60 and 60 <= Tm <= 75 and not poly_run',
}

def score_reference(metrics,accessibility,*,tm_policy="legacy_reference"):
    if tm_policy not in {"legacy_reference","sequence_descriptor_v2"}:raise ValueError("Unknown Tm score policy")
    if not isinstance(metrics,list) or not isinstance(accessibility,list):raise ValueError('Explicit metric and accessibility rows required')
    ids=[r['id'] for r in metrics];access_ids=[r['candidate_id'] for r in accessibility]
    if len(ids)!=len(set(ids)) or len(access_ids)!=len(set(access_ids)) or set(ids)!=set(access_ids):raise ValueError('Candidate/accessibility identity coverage mismatch')
    evidence={r['candidate_id']:r for r in accessibility};result=[]
    for original in metrics:
        row=copy.deepcopy(original);a=evidence[row['id']]
        if (row['target_start'],row['target_end'])!=(a['target_start'],a['target_end']):raise ValueError('Accessibility coordinates differ from candidate')
        u=numeric(a['unpaired_fraction'],'unpaired_fraction');tm=numeric(row['tm_celsius'],'Tm');gc=numeric(row['gc_percent'],'GC')
        if not 0<=u<=1 or not 0<=gc<=100:raise ValueError('Invalid fractional input')
        if type(row['poly_run']) is not bool:raise ValueError('Explicit poly_run boolean required')
        seq=row['aso_sequence_5_to_3'].upper().replace('U','T')
        if not seq or set(seq)-set('ACGT'):raise ValueError('Unambiguous ASO sequence required')
        if type(row['cpg_count']) is not int or row['cpg_count']!=seq.count('CG'):raise ValueError('CpG count does not match the ASO')
        distance=max(60-tm,0,tm-75)
        normalized={'accessibility':u,'specificity':0.,'conservation':0.,'thermo':max(0.,1-distance/20.),'target_quality':float(40<=gc<=60)}
        for name,weight in COMPONENTS.items():row[name+'_normalized']=normalized[name];row[name+'_component']=weight*normalized[name]
        penalties={'poly_gt':-3. if 'GGG' in seq or 'TTTT' in seq else 0.,'cpg':-1. if row['cpg_count']>0 else 0.,'immune_motif':-4. if row['immune_motifs'] else 0.}
        row.update(total_bonus=1.5 if u>=.8 else 0.,total_penalty=sum(penalties.values()),safety_penalty_breakdown=penalties,
            bonus_breakdown={'high_accessibility':1.5 if u>=.8 else 0.,'functional_domain':0.,'optimal_conservation':0.},
            rule_based_score_scale='points_0_100_base_plus_declared_adjustments',score_contract=CONTRACT,
            specificity_score_scope='provisional reference offset; assess specificity separately',conservation_score_scope='missing evidence; not biological nonconservation',
            tier1_pass=40<=gc<=60 and 60<=tm<=75 and not row['poly_run'])
        row['legacy_heuristic_score']=sum(row[name+'_component'] for name in COMPONENTS)+row['total_bonus']+row['total_penalty']
        result.append(row)
    definitions=dict(DEFINITIONS);contract=CONTRACT
    if tm_policy=='sequence_descriptor_v2':
        contract='aso_sequence_descriptor_policy_v2'
        definitions['thermo']='0 unearned points: composition descriptor has no calibrated binding-temperature score'
        definitions['hard_tier1']='sequence QC only; Tm descriptor is not a hard gate'
        for row in result:
            row['archived_comparison_score']=row['legacy_heuristic_score']
            row['archived_thermo_component']=row['thermo_component']
            row['archived_tier1_pass']=row['tier1_pass']
            row['legacy_heuristic_score']-=row['thermo_component']
            row['thermo_component']=0.;row['thermo_normalized']=0.
            row['tier1_pass']=40<=row['gc_percent']<=60 and not row['poly_run']
            row['score_contract']=contract
            row['tm_score_scope']='composition descriptor only; no thermodynamic points awarded'
    return {'contract':contract,'definitions':definitions,'candidates':result,'scientific_goal_passed':False,
        'limitation':'Exact archived screening comparison only. No activity, toxicity, chemistry calibration or specificity clearance is inferred.'}

def add_mapped_annotation_bonuses(rows, constraints):
    """Original +2 functional/+1.3 conservation bonuses with explicit evidence.

    Functional membership requires the whole binding interval inside a verified
    region. Optimal conservation uses the complete binding-site mean phyloP in
    the template's 2..4 band. These are declared heuristics, not calibration of
    the still-unspecified 20-point conservation component.
    """
    result=copy.deepcopy(rows)
    regions=[r for r in constraints if r.get('ranking_effect')=='allowed'
             and r.get('annotation_role')=='functional_domain']
    for row in result:
        matched=[r['annotation_id'] for r in regions
                 if r['mapped_start']<=row['target_start']<row['target_end']<=r['mapped_end']]
        evidence=row.get('conservation_evidence') or {}
        value=evidence.get('mean_phyloP')
        conserved=(evidence.get('coverage_complete') is True
                   and evidence.get('candidate_id')==row['id']
                   and evidence.get('target_start')==row['target_start']
                   and evidence.get('target_end')==row['target_end']
                   and evidence.get('source_artifact')
                   and type(value) in (int,float) and 2<=value<=4)
        functional=2.0 if matched else 0.0
        conservation=1.3 if conserved else 0.0
        prior=row['bonus_breakdown']
        delta=functional+conservation-prior.get('functional_domain',0)-prior.get('optimal_conservation',0)
        row['pre_annotation_rule_score']=row['legacy_heuristic_score']
        prior.update(functional_domain=functional,optimal_conservation=conservation)
        row['total_bonus']+=delta;row['legacy_heuristic_score']+=delta
        row['functional_annotation_ids']=matched
        row['annotation_bonus_contract']='whole_site_functional_region_plus2_complete_mean_phyloP_2_to_4_plus1_3_v1'
        row['annotation_bonus_interpretation']='Declared original-template heuristic bonuses; no calibrated efficacy or safety interpretation.'
    return result
