from __future__ import annotations
import copy, hashlib, json, math, re
from pathlib import Path
from typing import Any
BASELINE_PROMPT_SHA256 = 'b31ca22fc7f1e45f66162f877a4855897116be27f50a939ae9a941ffb4b745cb'

DEFAULT = {
    'version': 'web_aso_method_v1', 'template_prompt_sha256': BASELINE_PROMPT_SHA256,
    'generation': {'coverage_bins': 5, 'candidate_prefix': 'ASO',
                   'bounded_screen': False, 'sampling_policy': 'qc_position'},
    'scoring': {'specificity': 'unearned', 'conservation': 'unearned',
                'thermodynamics': 'unearned', 'target_quality': 'four_sequence_checks',
                'high_accessibility_threshold': None, 'mapped_annotation_bonuses': True},
    'selection': {'prescreen': 'region_round_robin', 'final': 'region_nonoverlap'},
    'models': {'activity_count':20, 'toxicity_count':10, 'toxicity_order':'nominees_then_activity'},
    'chemistry': {'include_sugar_edits': True, 'include_backbone_edits': True,
                  'max_design_candidates': 12, 'maximum_parents': 3,
                  'maximum_variants_per_parent': 2, 'evaluate_exploratory': True},
}

BASELINE_V2 = copy.deepcopy(DEFAULT)

BASELINE_V2['version'] = 'bound_aso_method_v2'

BASELINE_V2['generation']['coverage_bins'] = 10

BASELINE_V2['scoring'].update(specificity='transcript_unique', conservation='imputed_half',
    thermodynamics='rnahybrid_pool', target_quality='sequence_three_checks', high_accessibility_threshold=0.70)

BASELINE_V2['selection']['prescreen'] = 'score'

BASELINE_V2['selection']['final'] = 'evidence_review'

def method(overrides=None):
    result = copy.deepcopy(BASELINE_V2 if (overrides or {}).get('version') == BASELINE_V2['version'] else DEFAULT)
    for key, value in (overrides or {}).items():
        if key not in result:
            raise ValueError('Unknown scientific method field: ' + key)
        if isinstance(result[key], dict):
            if not isinstance(value, dict) or set(value) - set(result[key]):
                raise ValueError('Unknown scientific method option: ' + key)
            result[key].update(value)
        else:
            result[key] = value
    if result['version'] not in {DEFAULT['version'], BASELINE_V2['version']} or result['template_prompt_sha256'] != BASELINE_PROMPT_SHA256:
        raise ValueError('Method must reference the pinned current Web template')
    g, s, c = result['generation'], result['scoring'], result['chemistry']
    for value, low, high in [(g['coverage_bins'],1,50),(c['max_design_candidates'],1,100),
                             (c['maximum_parents'],1,3),(c['maximum_variants_per_parent'],1,2),
                             (result['models']['activity_count'],1,500),(result['models']['toxicity_count'],1,500)]:
        if type(value) is not int or not low <= value <= high:
            raise ValueError('Invalid method count')
    for value in [g['bounded_screen'],c['include_sugar_edits'],c['include_backbone_edits'],
                  c['evaluate_exploratory'],s['mapped_annotation_bonuses']]:
        if type(value) is not bool:
            raise ValueError('Method flags must be explicit booleans')
    if not isinstance(g['candidate_prefix'],str) or not g['candidate_prefix']:
        raise ValueError('Candidate prefix required')
    if g['sampling_policy'] not in {'qc_position','spatial_qc'}:
        raise ValueError('Unknown sampling policy')
    baseline = result['version'] == BASELINE_V2['version']
    if baseline and any(s[k] != BASELINE_V2['scoring'][k] for k in ('specificity','conservation','thermodynamics','target_quality','high_accessibility_threshold')):
        raise ValueError('Baseline scoring components must retain the declared normalization')
    if not baseline and (s['specificity'] not in {'unearned','transcript_unique'} or s['conservation'] != 'unearned' or s['thermodynamics'] != 'unearned'):
        raise ValueError('No supported normalization contract for this component')
    if s['target_quality'] not in {'four_sequence_checks','gc_only','sequence_three_checks'} or (not baseline and s['target_quality']=='sequence_three_checks'):
        raise ValueError('Unknown target quality formula')
    threshold = s['high_accessibility_threshold']
    if threshold is not None and (type(threshold) not in (int,float) or not math.isfinite(threshold) or not 0 <= threshold <= 1):
        raise ValueError('Invalid high accessibility threshold')
    if result['selection']['prescreen'] not in {'score','region_round_robin'} or result['selection']['final'] not in {'nonoverlap','region_nonoverlap','evidence_review'}:
        raise ValueError('Unknown selection method')
    if not baseline and result['selection']['final'] == 'evidence_review':
        raise ValueError('Evidence-first selection requires the versioned baseline method')
    if result['models']['toxicity_order'] not in {'nominees_then_activity','nominees_then_rule_score'}:
        raise ValueError('Unknown advisory toxicity order')
    if result['models']['toxicity_count'] > result['models']['activity_count']:
        raise ValueError('Toxicity cohort cannot exceed activity cohort')
    if not (c['include_sugar_edits'] or c['include_backbone_edits']):
        raise ValueError('At least one chemical edit class is required')
    return result

def fingerprint(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()

def score(metrics, accessibility, target_rna, specification, binding=None):
    from .fixed_aso_scoring import score_reference, COMPONENTS
    spec = method(specification)
    if spec['version'] == BASELINE_V2['version']:
        from .aso_baseline_scoring import score as baseline_score
        if binding is None:
            raise ValueError('Full-pool binding evidence required before scoring')
        result = baseline_score(metrics, accessibility, target_rna, binding, quality_policy='sequence_three_checks')
        result.update(method=spec, method_sha256=fingerprint(spec))
        for row in result['candidates']:
            row['method_sha256'] = fingerprint(spec)
        return result
    result = score_reference(metrics, accessibility, tm_policy='sequence_descriptor_v2')
    target = ''.join(target_rna.split()).upper().replace('T','U')
    for row in result['candidates']:
        s = spec['scoring']; a = row['accessibility_normalized']
        binding = row['target_binding_sequence_5_to_3'].upper().replace('T','U')
        if target[row['target_start']:row['target_end']] != binding:
            raise ValueError('Scoring target identity differs')
        occurrences = sum(target.startswith(binding,i) for i in range(len(target)-len(binding)+1))
        row['specificity_normalized'] = 1 / occurrences if s['specificity']=='transcript_unique' else 0.
        row['specificity_score_scope'] = ('within-target occurrence count, not transcriptome specificity'
            if s['specificity']=='transcript_unique' else 'unearned: no pre-panel calibrated specificity score')
        seq = row['aso_sequence_5_to_3']
        row['target_quality_normalized'] = (sum([18<=row['length']<=25,40<=row['gc_percent']<=60,
            'GGG' not in seq and 'TTTT' not in seq,not row['poly_run']])/4
            if s['target_quality']=='four_sequence_checks' else float(40<=row['gc_percent']<=60))
        threshold = s['high_accessibility_threshold']
        bonus = 1.5 if threshold is not None and a >= threshold else 0.
        row['bonus_breakdown']['high_accessibility'] = bonus
        row['total_bonus'] = bonus
        for name, weight in COMPONENTS.items():
            row[name+'_component'] = weight * row[name+'_normalized']
        row['legacy_heuristic_score'] = sum(row[k+'_component'] for k in COMPONENTS)+bonus+row['total_penalty']
        row['score_contract'] = spec['version']
        row['method_sha256'] = fingerprint(spec)
    result['definitions'].update(specificity=spec['scoring']['specificity'], conservation='unearned base points; mapped bonus is separate',
        thermo='unearned: no independently supported normalization',target_quality=spec['scoring']['target_quality'],
        bonus='high accessibility threshold: '+str(spec['scoring']['high_accessibility_threshold'])+'; mapped bonuses: '+str(spec['scoring']['mapped_annotation_bonuses']))
    result.update(contract=spec['version'],method=spec,method_sha256=fingerprint(spec))
    return result

def select(rows, count, *, region_preference=False, nonoverlap=False):
    """Rank within underrepresented regions; only a soft preference, never veto."""
    pending = sorted(rows,key=lambda r:(-r['legacy_heuristic_score'],r['target_start'],r['id']))
    if len({r['id'] for r in pending})!=len(pending):raise ValueError('Duplicate selection IDs')
    chosen=[];bin_counts={}
    while pending and len(chosen)<count:
        pool=pending
        if region_preference:
            least=min(bin_counts.get(r['coverage_bin'],0) for r in pending)
            pool=[r for r in pending if bin_counts.get(r['coverage_bin'],0)==least]
        if nonoverlap:
            independent=[r for r in pool if all(r['target_end']<=s['target_start'] or s['target_end']<=r['target_start'] for s in chosen)]
            pool=independent or pool
        row=pool[0];chosen.append(row);pending=[r for r in pending if r['id']!=row['id']]
        bin_counts[row.get('coverage_bin')]=bin_counts.get(row.get('coverage_bin'),0)+1
    return chosen
