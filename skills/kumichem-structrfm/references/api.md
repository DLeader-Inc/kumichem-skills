# API use

For inputs in the same authorized account and research attempt, prefer one quoted batch when the current schema supports it and the shared options match. Follow the advertised batch limits, retain each input's ID and requested seed where supported, and reconcile each returned item status. Keep the original operation key and observe accepted jobs by ID.

All commands below are for the host agent, not instructions the researcher must type. Substitute the actual installed Skill and a private run directory. Use the user’s private credentials JSON; never put its key in a command or prompt.

1. `python3 <skill>/scripts/client.py --run <run> --config <private-json> prepare`
2. Inspect `schema structrfm`; confirm availability, supported input and scientific scope.
3. Create/recover `session "structRFM RNA features and secondary structure"`.
4. Write the scientific request locally and `quote structrfm <request.json>`.
5. `submit structrfm <request.json> --operation <stable-operation-name>`.
6. `resume <stable-operation-name>` until terminal. Full evidence stays on disk; the console result is concise.
7. Interpret the evidence and `finish` after task/report review.

## Complete request example

```json
{
  "items": [
    {
      "id": "example",
      "sequence": "GGGAAACCC"
    }
  ],
  "operation": "embeddings"
}
```

This example is editable; it is not a required target or research scope.
