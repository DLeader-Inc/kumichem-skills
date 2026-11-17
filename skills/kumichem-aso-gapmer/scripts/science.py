#!/usr/bin/env python3
"""Deterministic helpers; host decides research strategy and writes the report."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
from client import digest, write_json
from frozen.sequence import compute_aso_candidate_metrics, generate_aso_candidate_universe, validate_aso_annotation_ledger
from frozen.aso_method_contract import score as legacy_score
from frozen.chemistry import build_aso_helm, _aso_chemistry_arrays

DEFAULT = {
    'version': 'interactive_gapmer_v1', 'target_accession': None,
    'chemistry': 'MOE_5_10_5_PS', 'mechanism': 'RNase_H',
    'candidate_count': 100, 'search_count': 20, 'recommendation_count': 5,
    'oligo_length': 20, 'coverage_bins': 10,
    'gc_percent': [40, 60], 'maximum_homopolymer': 3,
    'excluded_motifs': ['GGG', 'TTTT'],
    'search_references': ['hs_gencode_mature', 'hs_gencode_premrna'],
    'search_radius': 3, 'search_output': 'counts',
    'intended_target_scope': None, 'dosage_nM': None, 'delivery': None,
    'ranking': 'qc_accessibility', 'parameters_confirmed': False,
}


def config(value):
    unknown = set(value) - set(DEFAULT)
    if unknown: raise ValueError('Unknown configuration fields: ' + ', '.join(sorted(unknown)))
    out = dict(DEFAULT, **value)
    for key in ('candidate_count', 'search_count', 'recommendation_count', 'coverage_bins', 'oligo_length', 'maximum_homopolymer'):
        if type(out[key]) is not int or out[key] <= 0: raise ValueError(key + ' must be positive integer')
    if out['search_count'] > out['candidate_count']: raise ValueError('search_count cannot exceed candidate_count')
    if out['recommendation_count'] > out['search_count']: raise ValueError('recommendation_count cannot exceed search_count')
    if not 16 <= out['oligo_length'] <= 30 or out['candidate_count'] > 500 or out['coverage_bins'] > 50: raise ValueError('Local generator supports lengths 16–30, at most 500 candidates, and 50 bins; API limits are separate')
    if type(out['search_radius']) is not int or not 0 <= out['search_radius'] <= 4: raise ValueError('Search radius must be 0–4 under the current API contract')
    if not isinstance(out['gc_percent'], list) or len(out['gc_percent']) != 2 or any(type(x) not in (int, float) or not math.isfinite(x) for x in out['gc_percent']) or not 0 <= out['gc_percent'][0] <= out['gc_percent'][1] <= 100: raise ValueError('Invalid GC bounds')
    if not isinstance(out['excluded_motifs'], list) or any(not isinstance(m, str) or not m or set(m) - set('ACGT') for m in out['excluded_motifs']): raise ValueError('Excluded motifs must be DNA strings')
    if out['mechanism'] != 'RNase_H': raise ValueError('This skill covers RNase H gapmers; splicing efficacy is not supported')
    if out['ranking'] not in {'qc_accessibility', 'bound_aso_method_v2'}: raise ValueError('Use default ranking or explicit historical preset; custom ranking belongs in host selection rationale')
    return out


def generate(target, settings, annotations=None):
    settings = config(settings)
    target = ''.join(target.split()).upper().replace('T', 'U')
    if not settings['target_accession']: raise ValueError('Pin a versioned target accession first')
    gate = validate_aso_annotation_ledger(annotations or [], settings['target_accession'], len(target))
    # bounded_screen permits exhausted pools and deduplicates; does not trigger remote expansion.
    result = generate_aso_candidate_universe(target, gate['candidate_constraints'], gate,
        candidate_count=settings['candidate_count'], oligo_length=settings['oligo_length'],
        coverage_bins=settings['coverage_bins'], bounded_screen=True)
    result['candidates'] = compute_aso_candidate_metrics(result['candidates'], target) if result['candidates'] else []
    result.update(configuration=settings, configuration_sha256=digest(settings), target_sha256=hashlib.sha256(target.encode()).hexdigest(), annotation_gate=gate)
    return result


def accessibility_from_structure(target, candidates, structure):
    target = ''.join(target.split()).upper().replace('T', 'U')
    seq = structure.get('sequence', '').upper().replace('T', 'U')
    dots = structure.get('dot_bracket', '')
    if seq != target or len(dots) != len(target): raise ValueError('Full target structure sequence/length differs; map windows explicitly instead')
    if set(dots) - set('.()'): raise ValueError('Only unambiguous dot-bracket .() is supported by this accessibility extractor')
    depth = 0
    for c in dots:
        depth += (1 if c == '(' else -1 if c == ')' else 0)
        if depth < 0: raise ValueError('Unbalanced structure')
    if depth: raise ValueError('Unbalanced structure')
    validated = compute_aso_candidate_metrics(candidates, target)
    rows = []
    for row in validated:
        start, end = row['target_start'], row['target_end']
        rows.append({'candidate_id': row['id'], 'target_start': start, 'target_end': end,
                     'unpaired_fraction': dots[start:end].count('.') / (end-start)})
    return {'accessibility': rows, 'target_sha256': hashlib.sha256(target.encode()).hexdigest(),
            'structure_sha256': digest(structure), 'interpretation': 'Unpaired fraction in supplied full-target dot-bracket; not binding probability'}


def rank_candidates(metrics, accessibility, settings):
    settings = config(settings)
    ids = [r['id'] for r in metrics]
    if len(ids) != len(set(ids)): raise ValueError('Duplicate candidate IDs')
    access = {r['candidate_id']: r for r in accessibility}
    if len(access) != len(accessibility) or set(access) != set(ids): raise ValueError('Accessibility coverage differs from pool')
    rows = []
    for item in metrics:
        row = dict(item); a = access[row['id']]
        if (row['target_start'], row['target_end']) != (a['target_start'], a['target_end']): raise ValueError('Accessibility coordinates mismatch')
        v = a['unpaired_fraction']
        if type(v) not in (float, int) or not math.isfinite(v) or not 0 <= v <= 1: raise ValueError('Invalid accessibility')
        seq = row['aso_sequence_5_to_3']
        qc = {'length': row['length'] == settings['oligo_length'],
              'gc': settings['gc_percent'][0] <= row['gc_percent'] <= settings['gc_percent'][1],
              'homopolymer': row['max_homopolymer'] <= settings['maximum_homopolymer'],
              'motifs': not any(m in seq for m in settings['excluded_motifs']),
              'direction': row['direction_validated'] is True}
        row.update(sequence_qc=qc, sequence_qc_pass=all(qc.values()), accessibility_unpaired_fraction=v,
                   conservation_status='not_evaluated', specificity_status='not_searched', thermodynamic_score=None)
        rows.append(row)
    # Round-robin coverage makes diversity explicit; no fabricated single aggregate score.
    good = [r for r in rows if r['sequence_qc_pass']]
    selected = []; counts = {}
    while good and len(selected) < settings['search_count']:
        r = min(good, key=lambda r: (counts.get(r['coverage_bin'], 0), -r['accessibility_unpaired_fraction'], r['target_start'], r['id']))
        selected.append(r['id']); counts[r['coverage_bin']] = counts.get(r['coverage_bin'], 0) + 1; good.remove(r)
    return {'version': 'qc_accessibility_region_round_robin_v1', 'configuration': settings,
            'configuration_sha256': digest(settings), 'candidates': rows, 'proposed_search_ids': selected,
            'automatic_safety_or_efficacy_pass': False}


def check_selection(pool, selection):
    rows = {r['id']: r for r in pool['candidates']}; issues = []
    chosen = selection.get('candidates', [])
    if len({r.get('id') for r in chosen}) != len(chosen): issues.append('Duplicate chosen IDs')
    for entry in chosen:
        cid = entry.get('id'); row = rows.get(cid)
        if not row: issues.append('Unknown candidate: ' + str(cid)); continue
        if entry.get('aso_sequence_5_to_3') != row['aso_sequence_5_to_3']: issues.append(cid + ': candidate sequence differs from computed evidence')
        if not entry.get('rationale'): issues.append(cid + ': selection rationale missing')
        if entry.get('search_status') not in {'complete', 'unresolved', 'not_searched', 'failed'}: issues.append(cid + ': explicit search status required')
        if entry.get('search_status') != 'complete' and entry.get('recommendation_class') != 'exploratory': issues.append(cid + ': uncertain searches must be exploratory, not cleared')
        if entry.get('unknown_reference_bases') and entry.get('recommendation_class') != 'exploratory': issues.append(cid + ': ambiguous reference N requires exploratory disclosure')
        if entry.get('search_status') != 'complete' and not entry.get('limitations'): issues.append(cid + ': unresolved evidence needs limitations')
    if not chosen and not selection.get('no_recommendations_reason'): issues.append('Empty recommendation list needs explanation')
    if not selection.get('pool_sha256') == digest(pool): issues.append('Selection must reference the exact pool_sha256')
    return {'status': 'passed' if not issues else 'incomplete', 'issues': issues, 'biological_goal_passed': False}


def validate_report(root, manifest):
    root = Path(root).resolve(); issues = []; warnings = []
    def checked_file(entry, label):
        try:
            p = (root / entry['path']).resolve()
            if not p.is_relative_to(root): raise ValueError('outside run directory')
            if hashlib.sha256(p.read_bytes()).hexdigest() != entry['sha256']: raise ValueError('checksum mismatch')
            return p
        except (KeyError, OSError, ValueError) as exc:
            issues.append(label + ': ' + str(exc)); return None
    report = checked_file(manifest.get('report', {}), 'report')
    if report and len(report.read_text().strip()) < 100: issues.append('Report is empty or only a placeholder')
    evidence = manifest.get('evidence', [])
    if not evidence: issues.append('No evidence inventory')
    for e in evidence: checked_file(e, 'evidence ' + str(e.get('path')))
    required = {'target_and_context', 'methods_parameters', 'candidates_and_rationale', 'off_target', 'activity_applicability', 'toxicity_advisory', 'chemistry_variants', 'structures', 'limitations', 'references'}
    sections = manifest.get('sections', {})
    for name in sorted(required):
        if not sections.get(name): issues.append('Missing report section declaration: ' + name)
        elif report and sections[name] not in report.read_text(): issues.append('Declared section not found: ' + name)
    for item in manifest.get('claims', []):
        path = item.get('evidence_path')
        if path not in {e.get('path') for e in evidence}: issues.append('Claim references missing evidence: ' + str(path))
        if not item.get('interpretation'): issues.append('Claim interpretation missing')
    if not manifest.get('claims'): warnings.append('No structured claim ledger; numerical prose has not been checked')
    if manifest.get('independent_review', {}).get('status') != 'passed': warnings.append('Independent host review not passed or not performed')
    if manifest.get('scientific_goal_status') not in {'met', 'unmet', 'uncertain'}: issues.append('Explicit scientific_goal_status required')
    return {'status': 'incomplete' if issues else 'artifact_checks_passed', 'issues': issues, 'warnings': warnings,
            'scope': 'File integrity and declared coverage only; not independent semantic review or experimental validation'}


def main():
    p = argparse.ArgumentParser(); p.add_argument('command', choices=['defaults', 'generate', 'rank', 'legacy-score', 'select-check', 'report-check', 'export-csv', 'accessibility', 'chemistry'])
    p.add_argument('--input'); p.add_argument('--output', required=True); p.add_argument('--root')
    a = p.parse_args(); data = json.loads(Path(a.input).read_text()) if a.input else {}
    if a.command == 'defaults': result = DEFAULT
    elif a.command == 'generate': result = generate(data['target_rna'], data['configuration'], data.get('annotations'))
    elif a.command == 'accessibility': result = accessibility_from_structure(data['target_rna'], data['candidates'], data['structure'])
    elif a.command == 'chemistry':
        sequence, sugars, links = _aso_chemistry_arrays(data['aso_sequence_5_to_3'], data.get('chemistry_template'), data.get('sugar_mods'), data.get('backbone_mods'))
        result = {'aso_sequence_5_to_3':sequence,'sugar_mods':sugars,'backbone_mods':links,'helm':build_aso_helm(sequence,sugar_mods=sugars,backbone_mods=links),'interpretation':'Representation only; does not establish model training support'}
    elif a.command == 'rank': result = rank_candidates(data['metrics'], data['accessibility'], data['configuration'])
    elif a.command == 'legacy-score':
        if data.get('method', {}).get('version') != 'bound_aso_method_v2': raise ValueError('Historical replay must be explicitly requested')
        result = legacy_score(data['metrics'], data['accessibility'], data['target_rna'], data['method'], data['binding'])
    elif a.command == 'select-check': result = check_selection(data['pool'], data['selection'])
    elif a.command == 'report-check':
        if not a.root: raise ValueError('--root is required')
        result = validate_report(a.root, data)
    else:
        rows = data['candidates']; fields = sorted({k for row in rows for k in row})
        with Path(a.output).open('w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fields); writer.writeheader()
            for row in rows: writer.writerow({k: json.dumps(v, sort_keys=True) if isinstance(v, (dict, list)) else v for k, v in row.items()})
        return
    write_json(a.output, result)
    print(json.dumps({'output': a.output, 'status': result.get('status', 'written')}))

if __name__ == '__main__': main()
