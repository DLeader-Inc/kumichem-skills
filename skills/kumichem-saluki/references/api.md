# KumiChem Saluki API

Endpoint: https://api.kumichem.ai/api. Tool: `saluki`. Provide a private Auth0-account API key through `KUMICHEM_API_KEY_FILE` or existing client configuration; never print it.

Supply the complete mature transcript in transcript sense with explicit zero-based half-open cds_start/cds_end and positive exon_lengths in transcript order summing to its length. The CDS length must be divisible by three. An explicitly intronless construct uses exon_lengths=[sequence_length]. Do not invent splice/CDS annotations or submit a CDS fragment as a complete mature transcript. Limits:8items,12288nt/item,49152totalnt; no truncation. U is normalized to T.

Report stability_score, score_units=unitless_consensus_stability and direction=higher_more_stable. half_life_hours is null. The served official human f0_c0/head0 checkpoint is one model, not the published50-model ensemble. Natural mammalian transcript training does not calibrate modified therapeutic constructs, delivery, dose or absolute hours.

The example file is a deliberately synthetic connectivity fixture, not a validated biological construct or therapeutic recommendation. Replace it with authorized scientific inputs and verified annotations.

With MCP: kumichem_tool_contract, kumichem_batch_plan when needed, kumichem_quote, kumichem_submit and kumichem_job. Save the operation key and accepted job ID. Read full stored results for vectors/provenance without another inference.

Without MCP:

```bash
python scripts/client.py --run /private/mrna-run prepare
python scripts/client.py --run /private/mrna-run schema saluki
python scripts/client.py --run /private/mrna-run session "Supplied mRNA model comparison"
python scripts/client.py --run /private/mrna-run quote saluki /private/arguments.json
python scripts/client.py --run /private/mrna-run submit saluki /private/arguments.json --operation mrna-panel-v1
python scripts/client.py --run /private/mrna-run resume mrna-panel-v1
python scripts/client.py --run /private/mrna-run finish
```

Technical deployment parity is distinct from a held-out benchmark, new-gene applicability or wet-lab efficacy. Model version, checkpoint hashes and upstream licenses are returned in model_provenance.
