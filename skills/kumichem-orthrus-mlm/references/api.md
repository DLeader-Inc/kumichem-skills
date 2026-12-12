# KumiChem Orthrus MLM API

Endpoint: https://api.kumichem.ai/api. Tool: `orthrus_mlm`. Provide a private Auth0-account API key through `KUMICHEM_API_KEY_FILE` or existing client configuration; never print it.

Supply complete mature transcript items with id, sequence, zero-based half-open cds_start/cds_end and positive exon_lengths in transcript order summing to sequence length. CDS length is divisible by three. Use [sequence_length] only for explicitly intronless constructs. The six channels are A,C,G,T,first base of each CDS codon,last base of each exon; do not guess annotations or substitute a four-track tensor. Limits:8items,12000nt/item,24000totalnt. Optional include_nucleotide_embeddings=true is bounded to1024totalnt. No truncation.

The official checkpoint antichronology/orthrus-mlm-6-track uses contrastive+masked-LM pretraining. Report provenance and embedding_dimension=512. A trained downstream head is required for expression, half-life or activity prediction. Default compact views omit vectors; fetch the existing full job result for analysis rather than rerunning inference. GPU startup is included in the currently quoted batch floor.

The example file is a deliberately synthetic connectivity fixture, not a validated biological construct or therapeutic recommendation. Replace it with authorized scientific inputs and verified annotations.

With MCP: kumichem_tool_contract, kumichem_batch_plan when needed, kumichem_quote, kumichem_submit and kumichem_job. Save the operation key and accepted job ID. Read full stored results for vectors/provenance without another inference.

Without MCP:

```bash
python scripts/client.py --run /private/mrna-run prepare
python scripts/client.py --run /private/mrna-run schema orthrus_mlm
python scripts/client.py --run /private/mrna-run session "Supplied mRNA model comparison"
python scripts/client.py --run /private/mrna-run quote orthrus_mlm /private/arguments.json
python scripts/client.py --run /private/mrna-run submit orthrus_mlm /private/arguments.json --operation mrna-panel-v1
python scripts/client.py --run /private/mrna-run resume mrna-panel-v1
python scripts/client.py --run /private/mrna-run finish
```

Technical deployment parity is distinct from a held-out benchmark, new-gene applicability or wet-lab efficacy. Model version, checkpoint hashes and upstream licenses are returned in model_provenance.
