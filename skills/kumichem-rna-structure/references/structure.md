# Structure arguments and methods

`rna_structure` takes `{ "sequences": [{ "id": "...", "sequence": "..." }], "method": "viennarna" }`. Both single and batch requests use this shape. IDs must be unique and contain only letters, digits, underscore or hyphen (1–80 characters). Sequences accept A/C/G/T/U case-insensitively; calculations normalize T to U.

| Method | Current API scope | Meaning |
| --- | --- | --- |
| `viennarna` | Each supplied sequence up to 10000 nt | Unmodified RNA thermodynamic secondary structure; energy returned in kcal/mol where computed. |
| `rnafm` | Each explicitly supplied sequence/window up to 1022 nt | Learned RNA secondary-structure prediction; do not invent a thermodynamic energy or turn it into chemically modified duplex Tm. |

The common route accepts up to 100 sequences and 50000 total nucleotides per batch. Discover the current schema before relying on these snapshot limits. An API-compatible sequence length is not a quality guarantee; long folds may be costly. Each supplied sequence/window is one quoted item regardless of whether it came from the same transcript. The primitive `rnafm` alias has a different schema/cap; this skill's examples use the common `rna_structure` route.

For an explicit transcript window, save a local mapping with transcript accession/version, full-sequence SHA256, zero-based half-open `[start,end)` and the exact sliced sequence. Mapping is local provenance, not an extra unsupported API argument. Returned structure index 0 means the first supplied window base. A boundary or a different context can change a fold; never splice independent folds into a claimed full-transcript structure. Overlapping windows count as separate supplied items.

Compare the returned normalized sequence with the supplied sequence and ID, verify one dot-bracket character per base, and check balanced parentheses. Preserve any failed item rather than borrowing another item's structure. Keep raw output and method/version. A global versus local unpaired fraction, or ViennaRNA versus RNAFM prediction, represents a different calculation and should retain its label.

RNA secondary structure is not 3D, experimentally measured accessibility or a chemically modified binding affinity. Folding the letters of a DNA/LNA/PS ASO as RNA is at most an explicit unmodified RNA-form proxy. This skill does not calculate chemical modifications, duplex Tm, binding energy or chemical-mapping reactivity under the same endpoint.
