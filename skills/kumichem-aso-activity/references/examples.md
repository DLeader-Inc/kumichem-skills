# Complete activity examples

The JSON assets are fully specified request arguments. They contain a public MAP4K1 sequence context used in the archived acceptance example, not prediction results or a key. The example uses 200 nM/`Other`; this is a model-context example with missing delivery metadata, **not** a suggested experiment, default concentration or guaranteed inhibition.

| Asset | Demonstrates |
| --- | --- |
| [single-template.json](../assets/single-template.json) | One 16-nt ASO,116-nt RNA context, LNA3–DNA10–LNA3 with all 15 links PS. |
| [single-explicit.json](../assets/single-explicit.json) | The same chemical representation using 16 sugar entries and 15 explicit links. |
| [batch.json](../assets/batch.json) | Two designs with distinct IDs in one submission: the explicit baseline and a first-link PS→PO variant. Both have complete inputs. |

In the context the reverse-complementary target starts at zero-based index 50. The input sequence is an ASO in 5′→3′ direction; do not submit the sense target as the ASO. The two representations of the baseline normalize to the same chemistry. The variant demonstrates a new prediction request, not an improvement claim.

After runtime setup in [api.md](api.md), independently quote/submit the desired example:

```bash
python3 "$SKILL_DIR/scripts/client.py" --run "$KUMICHEM_RUN" quote aso_activity "$SKILL_DIR/assets/single-template.json"
python3 "$SKILL_DIR/scripts/client.py" --run "$KUMICHEM_RUN" submit aso_activity "$SKILL_DIR/assets/single-template.json" --operation example-1
python3 "$SKILL_DIR/scripts/client.py" --run "$KUMICHEM_RUN" resume example-1
python3 "$SKILL_DIR/scripts/client.py" --run "$KUMICHEM_RUN" quote aso_activity "$SKILL_DIR/assets/single-explicit.json"
python3 "$SKILL_DIR/scripts/client.py" --run "$KUMICHEM_RUN" submit aso_activity "$SKILL_DIR/assets/single-explicit.json" --operation example-2
python3 "$SKILL_DIR/scripts/client.py" --run "$KUMICHEM_RUN" resume example-2
python3 "$SKILL_DIR/scripts/client.py" --run "$KUMICHEM_RUN" quote aso_activity "$SKILL_DIR/assets/batch.json"
python3 "$SKILL_DIR/scripts/client.py" --run "$KUMICHEM_RUN" submit aso_activity "$SKILL_DIR/assets/batch.json" --operation example-3
python3 "$SKILL_DIR/scripts/client.py" --run "$KUMICHEM_RUN" resume example-3
```

Create the session once using the API workflow before submission. Each block names a separate example; do not execute every block unless all computations were requested. Completed results are stored in the run directory under `evidence/`. A lost response is recovered with the same operation, not a new one.
