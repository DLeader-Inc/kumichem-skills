# Activity contract and interpretation

Current SaaS arguments are either a single object or `{ "items": [ ... ], "batch_size": 64 }`. The same single-item fields apply to every batch member. The API schema is authoritative for transport limits; live model evidence is authoritative for applicability. Present `ui_options` are a convenience, not an exhaustive scientific coverage certificate.

| Field | Meaning |
| --- | --- |
| `id` | Stable item label; use distinct IDs within a batch for unambiguous joins. |
| `aso_sequence_5_to_3` | 1–40 A/C/G/T/U bases; provider normalizes U to T. Allowed length is not evidence that every length is equally represented. |
| `rna_context` | 1–1000 RNA/DNA-spelled bases; provider normalizes T to U. Training convention is the complementary binding site with 50-nt upstream and downstream flanks. Preserve real transcript boundaries instead of padding with invented sequence. |
| `chemistry_template` | Template name, mutually exclusive with both explicit arrays. |
| `sugar_mods`, `backbone_mods` | Both required when a template is absent. Position order follows the ASO 5′→3′ sequence. |
| `dosage` | Required numeric concentration in nM. Current schema range 0–100000 is a transport bound, **not** the validated model dose domain. |
| `transfection_method` | Exactly `Electroporation`, `Gymnosis`, `Other` or `Lipofection`. `Other` may represent missing source metadata; it does not define an experimental delivery protocol. |
| `target_gene`, `cell_line` | Optional descriptive metadata. They do not enter the model's predictor. Changing these labels alone cannot give a gene/cell-specific prediction. |

A batch currently accepts 1–2000 items. `batch_size` controls internal chunking, not the number of submitted designs or the charge. Quote the complete request. Server/inference versions can impose tighter internal chunk sizes.

## Chemistry actually represented by the deployed provider

Canonical sugar tokens are `DNA`, `MOE`, `CET`, `LNA`, `OME`, `AMINO`. Canonical internucleotide linkages are `PO`, `PS`, `MOP`. These are verified against the provider normalizer and model vocabulary, not inferred from a larger training repository's vocabulary. A represented component is not proof of adequate data for every joint pattern, dose, target or cell context.

Template grammar: `(LNA|OME|MOE|CET)_{left}_{DNA_gap}_{right}_{PS|PO}`. Wing and gap counts must all be positive and sum to the ASO length. Examples include `LNA_3_10_3_PS` for 16 nt and `MOE_5_10_5_PS` for 20 nt. `DNA_PO` and `DNA_PS` describe all-DNA sequences of the supplied length; `ALL_DNA_PO`/`ALL_DNA_PS` are aliases. Legacy aliases `5_10_5_MOE_PS` and `3_10_3_CET_PS` are also recognized. Names are uppercased and hyphens normalized to underscores. This grammar permits additional patterns; it does not establish RNase H performance or training support for them.

Explicit arrays allow arbitrary supported positional mixtures. `sugar_mods` has N entries. `backbone_mods` has N−1 linkages, or N entries with the **last** value `TERMINAL` (alias `<PAD>`). A terminal marker is not a linkage and cannot appear inside the chain. Prefer N−1 linkage entries for clarity. MOP-containing or asymmetric/mixed-sugar designs require explicit arrays.

Recognized aliases include `c-ET`→`CET`, `2'-MOE`→`MOE`, `2OME`/`2'-OME`/`2'-O-ME`/`2'-O-METHYL`→`OME`; `PD`/`O`→`PO`, `S`→`PS`. Canonical spellings are less ambiguous. The model's broader training utilities may mention RNA/FR/UNK; these are **not** trained user sugar options in this deployed provider vocabulary.

Unrecognized nonempty tokens can currently reach a disclosed `OTHER` fallback using the checkpoint's missing-chemistry embedding. `OTHER` is not a trained chemistry category; padding is not a chemical modification. Never describe fallback acceptance as chemistry support. If the user deliberately requests such exploration, preserve the original requested chemistry and returned `chemistry_substitutions`, `other_encoding` and applicability warnings prominently; do not silently replace it with a supported design.

## Evidence and results

Before choosing dose/delivery, inspect the relevant conditional training strata in `model_evidence`, including chemistry, length, missing delivery metadata and joint coverage where available. Do not infer support from the overall model's dose range. If the user's setting lacks coverage, explain this before submitting; let them retain an explicitly exploratory setting or choose an evidenced context. Do not invent a dose or delivery just because it appears in an example.

Check returned IDs, `target_site_positions_0based`, echoed lengths/dose/delivery/chemistry and warnings. Zero binding sites or multiple sites are interpretation problems to disclose; they are not proof of inactivity. A standard context places the target site at index 50. A single request's output may be top-level; a batch returns `predictions`.

Use `predicted_inhibition_percent` primarily for comparative ranking with model validation and context uncertainty. Do not clip, rescale or label a percentage as an experimental result. Changed chemistry requires new activity evaluation. The tool does not predict toxicity or splice-switching efficacy. Source snapshot hashes and the audited provider image digest are in [provenance.json](provenance.json); live discovery/results take precedence if the deployment changes.
