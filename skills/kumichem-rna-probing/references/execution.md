# Experimental read processing

Use the private configuration already installed for the whole suite. Commands below are for the agent to execute, not instructions the user must type. Replace local paths and keep the run directory private.

```sh
python scripts/client.py --run /path/to/study prepare
python scripts/client.py --run /path/to/study schema rna_probing
python scripts/client.py --run /path/to/study session 'Experimental RNA profiles'
python scripts/client.py --run /path/to/study upload /path/to/modified.fastq.gz
python scripts/client.py --run /path/to/study upload /path/to/untreated.fastq.gz
```

Each upload returns an account-owned ID after size/hash verification. The client persists its operation before the request, so retrying the same file recovers the upload after a lost response. Files must be four-line Phred+33 FASTQ, optionally gzip, at most 16 MiB each, with reads of 1–1000 bases. Total stored upload allowance is 128 MiB/account. Uploads expire after 24 hours. Use a new upload operation after expiry, not a new calculation when an accepted job already exists.

Populate `assets/example.json` with actual target sequence and returned IDs; its zeros/ones are placeholders, not public data. One reads entry is single-end; two are R1 then R2. Separate modified, untreated and optional denatured roles. ShapeMapper requires untreated controls. SEISMIC accepts only the modified sample per item; it does not silently process control subtraction or amplicon primers. Reference letters are DNA A/C/G/T; lower-case terminal primers matter for ShapeMapper amplicons.

```sh
python scripts/client.py --run /path/to/study quote rna_probing /path/to/arguments.json
python scripts/client.py --run /path/to/study submit rna_probing /path/to/arguments.json --operation profiles-01
python scripts/client.py --run /path/to/study resume profiles-01
python scripts/client.py --run /path/to/study download-files profiles-01
```

The quote uses maximum FASTQ records, counting both mates and all samples, not compressed file size. There are at most four items / two million records per batch and 30 minutes per item. The default per-item cap is 500,000 records; inputs beyond the quote are rejected, never silently sampled. SEISMIC quote also accounts for cluster count, EM starts and iterations. Completed units are charged even when the evidence is insufficient; a computational result does not promise biological adequacy. Unused reservations are released. Inspect the actual quote for current rates.

`minimum_reads` is the SEISMIC aligned-read requirement; `minimum_depth` is informative per-position depth (default 1000). Do not confuse these thresholds. Declare `reagent` explicitly. `paired_dovetail` defaults false; enable only for a compatible library, not to force success. SEISMIC runs without RNA folding; its clusters are experimental mutation profiles, not validated conformational structures. Defaults and bounded parameters are part of the recorded method.

Downloads verify SHA-256 and size, never overwrite differing local evidence, and retain relative output paths in metadata. Summary JSON shows metrics and a small file preview; full evidence lists all retained artifacts. `completed_no_usable_evidence`, `pipeline_failed`, `output_budget_exceeded`, and `execution_budget_exhausted` must remain visible in the report. Record warning/QC outputs and unresolved limitations. Default limits are an initial bounded hosted service, not a claim to support arbitrary sequencing datasets.

Example user request: “Process my modified and untreated SHAPE FASTQ files for this supplied reference. Ask me about library preparation if needed. Use ShapeMapper, show the credit quote, review coverage and normalization, and save the profile, QC figures and a short PDF locally.”
