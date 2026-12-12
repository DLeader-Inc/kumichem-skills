# KumiChem UTR-LM API

Endpoint: https://api.kumichem.ai/api. Tool: `utrlm`. Provide a private Auth0-account API key through `KUMICHEM_API_KEY_FILE` or existing client configuration; never print it.

Supply items with unique id and exactly50nt unambiguous A/C/G/T/U sequence,1..16items. U is normalized to T. No cropping/padding, gene lookup or UTR inference from CDS. Use the same50nt UTR inputs for an explicitly labeled comparison with Optimus50nt.

Report mrl_score on mean_ribosome_load_assay_scale, higher_more_ribosome_load. This is the author SISS unmodified MRL fold0 checkpoint with LabelScalerFalse/LabelLog2False and BOS pooling. It is not the10-fold ensemble or a translation-efficiency/expression head. Optimus50nt standardized scores use a different scale: compare ranks only with an appropriate evaluation, not raw score magnitude. Chemistry and dosage are not modeled.

The example file is a deliberately synthetic connectivity fixture, not a validated biological construct or therapeutic recommendation. Replace it with authorized scientific inputs and verified annotations.

With MCP: kumichem_tool_contract, kumichem_batch_plan when needed, kumichem_quote, kumichem_submit and kumichem_job. Save the operation key and accepted job ID. Read full stored results for vectors/provenance without another inference.

Without MCP:

```bash
python scripts/client.py --run /private/mrna-run prepare
python scripts/client.py --run /private/mrna-run schema utrlm
python scripts/client.py --run /private/mrna-run session "Supplied mRNA model comparison"
python scripts/client.py --run /private/mrna-run quote utrlm /private/arguments.json
python scripts/client.py --run /private/mrna-run submit utrlm /private/arguments.json --operation mrna-panel-v1
python scripts/client.py --run /private/mrna-run resume mrna-panel-v1
python scripts/client.py --run /private/mrna-run finish
```

Technical deployment parity is distinct from a held-out benchmark, new-gene applicability or wet-lab efficacy. Model version, checkpoint hashes and upstream licenses are returned in model_provenance.
