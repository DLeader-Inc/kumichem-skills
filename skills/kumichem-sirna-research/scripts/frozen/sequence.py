from __future__ import annotations
import copy, hashlib, json, math, re
from pathlib import Path
from typing import Any
def _safe_id(value: Any) -> str:
    text = re.sub(r"[^A-Za-z0-9_.-]+", "_", str(value or "rna"))
    return text.strip("._")[:80] or "rna"

def _aso_panel_sequence(candidate: dict[str, Any]) -> str:
    value = candidate.get("aso_sequence_5_to_3", candidate.get("sequence", ""))
    value = re.sub(r"\s+", "", str(value)).upper().replace("U", "T")
    if not value or re.search(r"[^ACGT]", value):
        raise ValueError("each candidate needs aso_sequence_5_to_3 (or sequence) containing A/C/G/T/U")
    return value

def _reverse_complement_rna(sequence: str) -> str:
    """Return the DNA-form 5'->3' ASO complementary to an RNA target window."""
    return sequence.upper().replace("T", "U").translate(str.maketrans("ACGU", "UGCA"))[::-1].replace("U", "T")

def compute_aso_candidate_metrics(
    candidates: list[dict[str, Any]],
    target_rna: str | None = None,
    sodium_mM: float = 50.0,
    oligo_concentration_nM: float = 250.0,
) -> list[dict[str, Any]]:
    """Compute deterministic sequence QC without choosing regions or weights.

    Tm uses the accepted salt/concentration-adjusted rule-based formula.
    It is a reproducible screening descriptor, not a chemistry-aware model.
    Coordinates are zero-based half-open and the ASO is always reported 5'->3'.
    """
    if not candidates:
        raise ValueError("candidates cannot be empty")
    if sodium_mM <= 0 or oligo_concentration_nM <= 0:
        raise ValueError("sodium_mM and oligo_concentration_nM must be positive")
    target = None
    if target_rna is not None:
        target = re.sub(r"\s+", "", target_rna).upper().replace("T", "U")
        if not target or re.search(r"[^ACGU]", target):
            raise ValueError("target_rna must contain only A/C/G/U/T")
    rows = []
    for index, candidate in enumerate(candidates, 1):
        if not isinstance(candidate, dict):
            raise ValueError("each candidate must be an object")
        row = dict(candidate)
        seq = _aso_panel_sequence(row)
        start = row.get("target_start", row.get("candidate_start"))
        end = row.get("target_end", row.get("candidate_end"))
        if start is not None and not isinstance(start, int):
            raise ValueError("candidate coordinates must be integers")
        if end is None and isinstance(start, int):
            end = start + len(seq)
        if isinstance(start, int) and isinstance(end, int) and end - start != len(seq):
            raise ValueError(f"candidate {row.get('id', index)} coordinate span does not equal sequence length")
        direction_valid = True
        if target is not None:
            if not isinstance(start, int) or not isinstance(end, int) or start < 0 or end > len(target):
                raise ValueError(f"candidate {row.get('id', index)} needs valid zero-based target coordinates")
            direction_valid = _reverse_complement_rna(target[start:end]) == seq
            if not direction_valid:
                raise ValueError(f"candidate {row.get('id', index)} is not reverse-complementary at its coordinates")
        gc = seq.count("G") + seq.count("C")
        max_run = max((len(match.group()) for match in re.finditer(r"([ACGT])\1*", seq)), default=0)
        tm = (2 * (seq.count("A") + seq.count("T")) + 4 * gc
                    + 16.6 * math.log10(sodium_mM / 1000.0)
                    + 0.41 * math.log10(oligo_concentration_nM / 250.0))
        row.update({
            "id": str(row.get("id", f"ASO_{index:03d}")),
            "aso_sequence_5_to_3": seq,
            "target_start": start, "target_end": end,
            "coordinate_system": "zero_based_half_open",
            "direction": "ASO_5_to_3_reverse_complement_of_target_5_to_3",
            "direction_validated": direction_valid,
            "length": len(seq), "gc_percent": round(100 * gc / len(seq), 3),
            "tm_celsius": round(tm, 3),
            "tm_method": "wallace_plus_monovalent_salt_and_concentration_screen_v1",
            "tm_parameters": {"sodium_mM": float(sodium_mM), "oligo_concentration_nM": float(oligo_concentration_nM)},
            "tm_chemistry_scope": (
                "rule-based composition screening descriptor; does not parameterize "
                "MOE, 2'-OMe, cET, LNA, phosphorothioate or mixed-gapmer effects"
            ),
            "max_homopolymer": max_run,
            "poly_run": max_run >= 4,
            "cpg_count": len(re.findall("CG", seq)),
            "immune_motifs": [motif for motif in ("CG", "GTC", "TTC", "TGCT") if motif in seq],
        })
        rows.append(row)
    return rows

def validate_aso_annotation_ledger(
    annotations: list[dict[str, Any]],
    target_accession: str,
    target_length: int,
) -> dict[str, Any]:
    """Apply a generic provenance-completeness gate to target annotations.

    This validates the audit trail and coordinate bounds, not the scientific
    truth of a paper. Coordinate-dependent records are ranking-eligible only
    when the caller records review of a resolvable source location and an
    explicit mapping to the exact versioned target.
    """
    if not str(target_accession).strip() or "." not in str(target_accession):
        raise ValueError("target_accession must be versioned, for example NM_000000.1")
    if int(target_length) <= 0:
        raise ValueError("target_length must be positive")
    required = ("source_id", "source_locator", "source_coordinate_system",
                "mapping_method", "target_accession", "mapped_start", "mapped_end")
    normalized, candidate_constraints, prohibited_ids = [], [], []
    for index, source in enumerate(annotations):
        if not isinstance(source, dict):
            raise ValueError(f"annotations[{index}] must be an object")
        row = dict(source)
        row.setdefault("annotation_id", f"annotation_{index + 1}")
        coordinate_dependent = bool(row.get("coordinate_dependent", True))
        reasons: list[str] = []
        if not coordinate_dependent:
            reasons.append("context_only_not_coordinate_dependent")
        else:
            for field in required:
                value = row.get(field)
                if value is None or (isinstance(value, str) and not value.strip()):
                    reasons.append(f"missing_{field}")
            # Literature discovery records and agent-authored prose do not
            # independently verify transcript coordinates. Accept a coordinate
            # for ranking only when it was explicitly supplied by the user or
            # when a non-agent mapping producer left a completed artifact.
            evidence_origin = str(row.get("evidence_origin", "")).strip()
            mapping_verification = row.get("mapping_verification")
            if evidence_origin != "user_supplied":
                if not isinstance(mapping_verification, dict):
                    reasons.append("missing_independent_mapping_verification")
                else:
                    producer = str(mapping_verification.get("producer", "")).strip()
                    status = str(mapping_verification.get("status", "")).strip()
                    artifact_path = str(mapping_verification.get("artifact_path", "")).strip()
                    if status != "completed":
                        reasons.append("mapping_verification_not_completed")
                    if not producer or producer.casefold() in {"agent", "llm", "model"}:
                        reasons.append("mapping_verification_producer_not_independent")
                    if not artifact_path or not Path(artifact_path).is_file():
                        reasons.append("mapping_verification_artifact_missing")
            if row.get("target_accession") != target_accession:
                reasons.append("target_accession_mismatch")
            if row.get("source_record_reviewed") is not True:
                reasons.append("source_record_not_reviewed")
            if row.get("evidence_status") != "verified":
                reasons.append("evidence_status_not_verified")
            start, end = row.get("mapped_start"), row.get("mapped_end")
            if (not isinstance(start, int) or isinstance(start, bool)
                    or not isinstance(end, int) or isinstance(end, bool)):
                reasons.append("mapped_coordinates_not_integers")
            elif not 0 <= start < end <= int(target_length):
                reasons.append("mapped_coordinates_out_of_bounds")
        eligible = coordinate_dependent and not reasons
        row["ranking_eligible"] = eligible
        row["validated_evidence_status"] = "verified" if eligible else "unknown"
        row["validation_reasons"] = reasons
        row["ranking_effect"] = "allowed" if eligible else "zero"
        if eligible:
            candidate_constraints.append({
                "annotation_id": row["annotation_id"], "mapped_start": row["mapped_start"],
                "mapped_end": row["mapped_end"], "annotation_role": row.get("annotation_role"),
                "ranking_effect": "allowed", "source_id": row.get("source_id"),
            })
        else:
            prohibited_ids.append(row["annotation_id"])
            if "mapped_start" in row:
                row["proposed_mapped_start"] = row.pop("mapped_start")
            if "mapped_end" in row:
                row["proposed_mapped_end"] = row.pop("mapped_end")
        normalized.append(row)
    gate_payload = {
        "gate_version": 2,
        "target_accession": target_accession,
        "target_length": int(target_length),
        "candidate_constraints": candidate_constraints,
        "prohibited_ranking_annotation_ids": prohibited_ids,
    }
    annotation_validation_id = hashlib.sha256(
        json.dumps(gate_payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    return {
        "status": "completed", "target_accession": target_accession,
        "target_length": int(target_length), "annotations": normalized,
        "candidate_constraints": candidate_constraints,
        "prohibited_ranking_annotation_ids": prohibited_ids,
        "annotation_validation_id": annotation_validation_id,
        "annotation_gate_version": 2,
        "ranking_eligible_count": len(candidate_constraints),
        "excluded_count": len(prohibited_ids),
        "next_action": "generate_candidates_with_returned_constraints",
        "repair_required": False,
        "exclusion_policy": "Excluded annotations are an accepted gate outcome, not a failed workflow step. Continue with the returned constraints (including an empty list). Do not repeatedly edit provenance to make exclusions pass; reconsider only when genuinely new source or independent mapping evidence is available.",
        "next_step_contract": "Candidate sampling, preferred/avoid regions, filters, bonuses and penalties must be derived only from candidate_constraints. When it is empty, use no annotation-derived coordinate constraint and do not reconstruct one from annotations or biological context.",
        "scope_warning": "This gate validates provenance completeness and coordinate bounds; it does not independently establish that a source claim is scientifically true.",
    }

def generate_aso_candidate_universe(
    target_rna: str,
    candidate_constraints: list[dict[str, Any]],
    annotation_validation: dict[str, Any],
    candidate_count: int = 100,
    oligo_length: int = 20,
    coverage_bins: int = 5,
    candidate_prefix: str = "ASO",
    bounded_screen: bool = False,
    sampling_policy: str = "qc_position",
) -> dict[str, Any]:
    """Generate a diversity-preserving universe from validator-approved constraints."""
    target = re.sub(r"\s+", "", target_rna).upper().replace("T", "U")
    if not target or re.search(r"[^ACGU]", target):
        raise ValueError("target_rna must contain only A/C/G/U/T")
    if not isinstance(annotation_validation, dict) or annotation_validation.get("status") != "completed":
        raise ValueError("annotation_validation must be the completed validate_aso_annotation_ledger result")
    gate_payload = {
        "gate_version": annotation_validation.get("annotation_gate_version"),
        "target_accession": annotation_validation.get("target_accession"),
        "target_length": annotation_validation.get("target_length"),
        "candidate_constraints": annotation_validation.get("candidate_constraints"),
        "prohibited_ranking_annotation_ids": annotation_validation.get("prohibited_ranking_annotation_ids"),
    }
    expected_validation_id = hashlib.sha256(
        json.dumps(gate_payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    if (annotation_validation.get("annotation_gate_version") != 2
            or annotation_validation.get("annotation_validation_id") != expected_validation_id):
        raise ValueError("annotation_validation is missing a valid validator-issued gate identifier")
    if annotation_validation.get("target_length") != len(target):
        raise ValueError("annotation_validation target_length does not match target_rna")
    if annotation_validation.get("candidate_constraints") != candidate_constraints:
        raise ValueError("candidate_constraints must exactly match annotation_validation.candidate_constraints")
    if not 16 <= int(oligo_length) <= 30 or len(target) < int(oligo_length):
        raise ValueError("oligo_length must be 16-30 and no longer than target_rna")
    if not 1 <= int(candidate_count) <= 1000:
        raise ValueError("candidate_count must be between 1 and 1000")
    if bounded_screen and int(candidate_count) > 500:
        raise ValueError("Bounded screening permits at most 500 unique sequences")
    if not 1 <= int(coverage_bins) <= 50:
        raise ValueError("coverage_bins must be between 1 and 50")
    for index, item in enumerate(candidate_constraints):
        if not isinstance(item, dict) or item.get("ranking_effect") != "allowed":
            raise ValueError(f"candidate_constraints[{index}] is not validator-approved")

    allowed_starts = list(range(len(target) - int(oligo_length) + 1))
    avoid = [(int(x["mapped_start"]), int(x["mapped_end"])) for x in candidate_constraints
             if str(x.get("annotation_role", "")).lower() in {"avoid", "exclude"}]
    if avoid:
        allowed_starts = [start for start in allowed_starts
                          if not any(start < end and start + int(oligo_length) > begin for begin, end in avoid)]
    if len(allowed_starts) < int(candidate_count) and not bounded_screen:
        raise ValueError("validated constraints leave fewer windows than candidate_count")

    if sampling_policy not in {"qc_position", "spatial_qc"}:
        raise ValueError("Unknown candidate sampling policy")
    scored: list[dict[str, Any]] = []
    for start in allowed_starts:
        binding = target[start:start + int(oligo_length)]
        gc = (binding.count("G") + binding.count("C")) / int(oligo_length)
        run = max((len(m.group(0)) for m in re.finditer(r"A+|C+|G+|U+", binding)), default=0)
        neutral_qc = 100.0 - abs(gc - 0.5) * 100.0 - max(0, run - 3) * 8.0
        bin_index = min(int(coverage_bins) - 1, start * int(coverage_bins) // max(1, len(target)))
        scored.append({"target_start": start, "target_end": start + int(oligo_length),
                       "target_binding_sequence_5_to_3": binding,
                       "aso_sequence_5_to_3": _reverse_complement_rna(binding),
                       "generation_qc_score": round(neutral_qc, 3), "coverage_bin": bin_index + 1})
    by_bin = {index: [] for index in range(1, int(coverage_bins) + 1)}
    for row in scored:
        by_bin[row["coverage_bin"]].append(row)
    for rows in by_bin.values():
        rows.sort(key=lambda x: (-x["generation_qc_score"], x["target_start"]))
    if sampling_policy == 'spatial_qc':
        # Optional declared method. Incremental distances avoid cubic tie scans.
        for bin_id, group in by_bin.items():
            ordered, pending = [], list(group)
            distance = {r['target_start']: 0 for r in pending}
            while pending:
                choice = min(pending, key=lambda r:(-r['generation_qc_score'],
                    -distance[r['target_start']], r['target_start']))
                ordered.append(choice);pending.remove(choice)
                for row in pending:
                    gap = abs(row['target_start']-choice['target_start'])
                    distance[row['target_start']] = gap if len(ordered)==1 else min(distance[row['target_start']],gap)
            by_bin[bin_id] = ordered
    selected: list[dict[str, Any]] = []
    seen_sequences: set[str] = set()
    while len(selected) < int(candidate_count):
        progressed = False
        for index in range(1, int(coverage_bins) + 1):
            if by_bin[index] and len(selected) < int(candidate_count):
                row = by_bin[index].pop(0)
                progressed = True
                if bounded_screen and row['aso_sequence_5_to_3'] in seen_sequences:
                    continue
                selected.append(row)
                seen_sequences.add(row['aso_sequence_5_to_3'])
        if not progressed:
            break
    if not bounded_screen:
        selected.sort(key=lambda x: x["target_start"])
    for index, row in enumerate(selected, 1):
        row["id"] = (f"{_safe_id(candidate_prefix)}_{row['target_start']:07d}_{int(oligo_length)}"
                     if bounded_screen else f"{_safe_id(candidate_prefix)}_{index:03d}")
        row["candidate_start"], row["candidate_end"] = row["target_start"], row["target_end"]
    bin_counts = {str(index): sum(row["coverage_bin"] == index for row in selected)
                  for index in range(1, int(coverage_bins) + 1)}
    return {"status": "completed", "candidates": selected,
            "coverage_manifest": {"target_interval": [0, len(target)],
                                  "annotation_validation_id": annotation_validation["annotation_validation_id"],
                                  "constraints_source": "validate_aso_annotation_ledger.candidate_constraints",
                                  "candidate_constraints_count": len(candidate_constraints),
                                  "empty_constraints_policy": "full_target_no_annotation_exclusions",
                                  "coverage_bins": int(coverage_bins), "sampling_policy": sampling_policy, "per_bin_candidate_count": bin_counts,
                                  "bounded_screen": bounded_screen,
                                  "requested_candidates": int(candidate_count),
                                  "actual_candidates": len(selected),
                                  "candidate_universe_exhausted": bounded_screen and len(selected) < int(candidate_count),
                                  "min_target_start": min((row["target_start"] for row in selected), default=None),
                                  "max_target_end": max((row["target_end"] for row in selected), default=None)},
            "scoring_scope": "generation QC and diversity only; agent must add complete legacy scoring"}
