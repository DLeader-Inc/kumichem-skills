# KumiChem Optimus5Prime API

Endpoint: https://api.kumichem.ai/api. Tool: `optimus5prime`. Provide a private Auth0-account API key through `KUMICHEM_API_KEY_FILE` or existing client configuration; never print it.

Supply items with id and unambiguous sequence,1..64items. Shared checkpoint=50nt(default) requires exactly50 bases per item; checkpoint=25nt requires exactly25. U is normalized to T. Do not crop/pad a longer UTR silently, infer the UTR from a CDS, or mix lengths in one batch.

Report mrl_score and its exact score_units. Original2019 50nt main_MRL_model outputs standardized_mrl;2024 25nt model outputs mean_ribosome_load_assay_scale. Higher means more ribosome load within that checkpoint. Do not compare raw scores between checkpoints or call standardized values literal ribosome counts. No inverse scaler, chemistry, dose, protein-yield or full-construct calibration is provided.

The example file is a deliberately synthetic connectivity fixture, not a validated biological construct or therapeutic recommendation. Replace it with authorized scientific inputs and verified annotations.

With MCP: kumichem_tool_contract, kumichem_batch_plan when needed, kumichem_quote, kumichem_submit and kumichem_job. Save the operation key and accepted job ID. Read full stored results for vectors/provenance without another inference.

Without MCP:

```bash
python scripts/client.py --run /private/mrna-run prepare
python scripts/client.py --run /private/mrna-run schema optimus5prime
python scripts/client.py --run /private/mrna-run session "Supplied mRNA model comparison"
python scripts/client.py --run /private/mrna-run quote optimus5prime /private/arguments.json
python scripts/client.py --run /private/mrna-run submit optimus5prime /private/arguments.json --operation mrna-panel-v1
python scripts/client.py --run /private/mrna-run resume mrna-panel-v1
python scripts/client.py --run /private/mrna-run finish
```

Technical deployment parity is distinct from a held-out benchmark, new-gene applicability or wet-lab efficacy. Model version, checkpoint hashes and upstream licenses are returned in model_provenance.
