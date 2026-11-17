# Example task

Look up HBB in the GWAS Catalog and gnomAD on GRCh38. Summarize available human genetic evidence, including any retrieval limits, without inventing a drug safety score.

All targets, sequences and conditions above are editable examples. The agent translates the request into the discovered schema; users do not need to write JSON.

## Complete request example

```json
{
  "items": [
    {
      "id": "HBB",
      "resource": "associations",
      "filters": {
        "mapped_gene": "HBB"
      },
      "max_records": 100,
      "max_pages": 2
    }
  ]
}
```
