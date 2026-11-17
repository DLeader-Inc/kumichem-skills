# Advanced RNA research methods

Discover `rna_analysis` availability and input schema first. It is account-restricted pending commercial authorization; an unavailable/forbidden result is not permission to bypass authentication or use old public endpoints.

Inputs are `items` with unique `id`, `sequence` and `analysis`. Modes include ensemble, accessibility, duplex, cofold, interaction, terminal_energy, consensus, pseudoknot and constrained. Use `partner` for paired/interaction methods and a true aligned RNA set for consensus. Quote actual inputs before submission; use the standard client to resume accepted jobs and download files with SHA-256 checks.

Examples (parameters remain editable):

```json
{"items":[{"id":"ensemble_example","sequence":"GGGAAACCCGGGAAACCC","analysis":"ensemble","samples":3,"seed":17},{"id":"accessibility_example","sequence":"GGGAAACCCGGGAAACCC","analysis":"accessibility","window":18,"max_span":15,"unpaired_length":4}]}
```

```json
{"items":[{"id":"interaction_example","sequence":"GGGAAACCCGGGAAACCC","partner":"GGGUUUCCC","analysis":"interaction","interaction_length":25,"opening_length":4,"include_both":true}]}
```

For constraints, supply one normalized measured reactivity or null per position. SHAPE uses ViennaRNA Deigan (explicit slope/intercept); conventional DMS uses RNAstructure 6.5 `--DMS` pseudoenergy restraints on measured A/C positions, ignoring and reporting supplied non-A/C values. Do not substitute predicted reactivity for experimental probing, or treat a DMS profile as SHAPE. Missing reactivity is not zero. Compare restrained energies only under the same engine and constraint method.

Native results keep complete pair probabilities/profiles in files, not long JSON arrays. Compact API metrics are not the whole scientific evidence. `no_valid_interaction` is a calculation outcome, not proof that binding is biologically impossible. Local context coordinates, method/version and all limitations belong in reports. None of these methods predicts modified-base Tm or clinical efficacy. Four items per job and length limits are explicit in discovery; larger targets require recorded windows rather than silent truncation.
