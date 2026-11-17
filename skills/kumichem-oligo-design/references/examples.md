# Example task

Plan a 3–10–3 LNA gapmer with PS linkages for AGCAGGTCATAGTGGT. Show the per-position chemistry and sequence QC, without predicting activity.

All targets, sequences and conditions above are editable examples. The agent translates the request into the discovered schema; users do not need to write JSON.

## Complete request example

```json
{
  "items": [
    {
      "id": "gapmer_example",
      "sequence": "AGCAGGTCATAGTGGT",
      "operation": "gapmer",
      "left_wing": 3,
      "right_wing": 3,
      "wing_sugar": "LNA",
      "backbone": "PS"
    }
  ]
}
```
