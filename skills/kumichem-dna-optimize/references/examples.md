# Example task

Remove the EcoRI recognition sequence GAATTC from CDS ATGGAATTCTAA while preserving its protein sequence. Keep the original and show whether each constraint passes.

All targets, sequences and conditions above are editable examples. The agent translates the request into the discovered schema; users do not need to write JSON.

## Complete request example

```json
{
  "items": [
    {
      "id": "cds",
      "sequence": "ATGGAATTCTAA",
      "mode": "cds",
      "constraints": [
        {
          "kind": "avoid_pattern",
          "pattern": "GAATTC"
        }
      ],
      "max_random_iterations": 500,
      "seed": 17
    }
  ]
}
```
