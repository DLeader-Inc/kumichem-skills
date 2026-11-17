from __future__ import annotations
import copy, hashlib, json, math, re
from pathlib import Path
from typing import Any
"""Executable scoring from bound session 2ce1e9fa, with explicit provenance.

This reproduces historical scoring, including its old Tm check. It is not the
updated Tm policy and must not silently become that policy. Missing binding
calculations are errors, not zero scores. Conservation is an imputed constant.
"""

import hashlib

import math

from .fixed_aso_scoring import COMPONENTS, score_reference

CONTRACT = 'bound_2ce1e9fa_rnahybrid_score_v1'

def score(metrics, accessibility, target_rna, binding, *, quality_policy='historical_four_checks'):
    if quality_policy not in {'historical_four_checks', 'sequence_three_checks'}:
        raise ValueError('Unknown baseline quality policy')
    target = ''.join(target_rna.split()).upper().replace('T', 'U')
    if not target or set(target) - set('ACGU'):
        raise ValueError('Unambiguous target RNA required')
    ids = {r['id'] for r in metrics}
    if not ids:
        raise ValueError('Nonempty candidate pool required')
    records = binding.get('results', [])
    if len(records) != len(ids) or {r['candidate_id'] for r in records} != ids:
        raise ValueError('Full-pool RNAhybrid identity coverage required')
    energies = {}
    by_id = {r['id']: r for r in metrics}
    for record in records:
        candidate = by_id[record['candidate_id']]
        if record.get('status') != 'completed':
            raise ValueError('All pool binding calculations must complete')
        if record.get('query_sequence', '').upper().replace('U', 'T') != candidate['aso_sequence_5_to_3'].upper().replace('U', 'T'):
            raise ValueError('Binding query sequence differs')
        for key in ('target_start', 'target_end'):
            if record.get(key) != candidate[key]:
                raise ValueError('Binding coordinates differ')
        energy = record.get('mfe_kcal_mol')
        if type(energy) not in (int, float) or not math.isfinite(energy):
            raise ValueError('Finite RNAhybrid MFE required')
        energies[record['candidate_id']] = energy
    digest = hashlib.sha256(target.encode()).hexdigest()
    if binding.get('target_sha256') != digest:
        raise ValueError('Binding target identity differs')
    best, worst = min(energies.values()), max(energies.values())
    if best == worst:
        # The final historical code divides by zero in this case. Do not invent
        # an unreviewed scientific tie policy while claiming exact reproduction.
        raise ValueError('Constant MFE pool requires an explicit normalization policy')
    result = score_reference(metrics, accessibility, tm_policy='sequence_descriptor_v2')
    for row in result['candidates']:
        for key in ('archived_comparison_score', 'archived_thermo_component', 'archived_tier1_pass'):
            row.pop(key, None)
        site = row['target_binding_sequence_5_to_3'].upper().replace('T', 'U')
        if target[row['target_start']:row['target_end']] != site:
            raise ValueError('Candidate site differs from target')
        # Preserve historical str.count semantics, including nonoverlapping hits.
        occurrences = target.count(site)
        a = round(row['accessibility_normalized'], 6)
        normalized = {
            'accessibility': a,
            'specificity': round(1 / occurrences, 6),
            'conservation': 0.5,
            'thermo': round((energies[row['id']] - worst) / (best - worst), 6),
            'target_quality': round(sum((40 <= row['gc_percent'] <= 60,
                not row['poly_run'], row['length'] == 20,
                60 <= row['tm_celsius'] <= 75)) / 4, 6),
        }
        if quality_policy == 'sequence_three_checks':
            normalized['target_quality'] = round(sum((40 <= row['gc_percent'] <= 60,
                not row['poly_run'], row['length'] == 20)) / 3, 6)
        for name, weight in COMPONENTS.items():
            row[name + '_normalized'] = normalized[name]
            row[name + '_component'] = round(weight * normalized[name], 6)
        bonus = 1.5 if a >= 0.70 else 0.0
        row.update(total_bonus=bonus, score_contract=CONTRACT,
            tier1_pass=40 <= row['gc_percent'] <= 60 and 60 <= row['tm_celsius'] <= 75 and not row['poly_run'],
            binding_site_occurrences_in_transcript=occurrences,
            rnahybrid_mfe_kcal_mol=energies[row['id']],
            specificity_score_scope='within-target nonoverlapping occurrence count; not transcriptome off-target clearance',
            conservation_score_scope='imputed 0.5, not measured conservation',
            conservation_score_status='imputed',
            tm_score_scope='historical replay only: 60–75 descriptor check in Q; T is RNAhybrid MFE')
        row['bonus_breakdown']['high_accessibility'] = bonus
        row['legacy_heuristic_score'] = round(sum(row[n + '_component'] for n in COMPONENTS)
            + bonus + row['total_penalty'], 6)
        if quality_policy == 'sequence_three_checks':
            row['tier1_pass'] = 40 <= row['gc_percent'] <= 60 and not row['poly_run'] and row['length'] == 20
            row['tm_score_scope'] = 'sequence descriptor only; excluded from Q; T uses RNAhybrid MFE'
            row['score_contract'] = CONTRACT + '_sequence_q_v2'
    result.update(contract=CONTRACT, definitions={
        'specificity': '25 / within-target site occurrences (str.count)',
        'conservation': '20 * 0.5 imputed constant; not a measurement',
        'thermo': '15 * (MFE - pool_worst) / (pool_best - pool_worst)',
        'target_quality': '10 * mean(GC40–60, no poly_run, length20, historical Tm60–75)',
        'accessibility': '30 * round(full-transcript unpaired fraction, 6)',
        'bonus': '+1.5 when rounded accessibility >= 0.70',
        'penalties': '-3 GGG/TTTT, -1 CpG, -4 any immune motif; each once',
    }, normalization_pool={'candidate_ids': sorted(ids), 'target_sha256': digest,
        'best_mfe_kcal_mol': best, 'worst_mfe_kcal_mol': worst},
        limitation='Historical arithmetic replay; not updated Tm policy, experimental efficacy, or off-target clearance.')
    if quality_policy == 'sequence_three_checks':
        result['contract'] = CONTRACT + '_sequence_q_v2'
        result['definitions']['target_quality'] = '10 * mean(GC40–60, no poly_run, length20); Tm excluded'
        result['limitation'] = 'Baseline score with authorized Tm removal; Q averages three checks. No experimental efficacy or off-target clearance is inferred.'
    return result
