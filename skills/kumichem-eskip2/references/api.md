# eSkip2 inputs and operations

Endpoint: `https://api.kumichem.ai/api`. Supply a private credential file through `KUMICHEM_API_KEY_FILE` (mode 0600), or the existing KumiChem client configuration. Never send customer API keys directly to model Cloud Run URLs.

The tool is `eskip2`. A request contains `items`, 1..64 candidates. Each item has:

| Field | Meaning |
|---|---|
| `id` | Unique candidate ID, letters/digits/underscore/hyphen, up to 80 characters |
| `upstream_intron` | Exactly 50 nt immediately upstream of the exon, transcript sense |
| `exon_sequence` | Entire intended exon, 1..400 nt |
| `downstream_intron` | Exactly 50 nt immediately downstream, transcript sense |
| `target_regions` | One or two ordered, nonoverlapping `{start,end}` intervals in the full 101..500 nt context |

Use unambiguous A/C/G/T/U; U is normalized to T. Total masked length is bounded to 8..60 nt in this service release. These are serving bounds, not experimentally validated length recommendations. Adjacent intervals are allowed, but separated regions represent a dual-region intervention; they do not by themselves specify oligonucleotide chemistry or sequence connectivity.

With MCP use `kumichem_tool_contract`, `kumichem_quote`, `kumichem_submit`, and `kumichem_job`. Keep the operation key and returned job ID. Read the stored full result when provenance is needed; do not submit the same design again merely to obtain details.

Without MCP:

```bash
python scripts/client.py --run /private/eskip-run prepare
python scripts/client.py --run /private/eskip-run schema eskip2
python scripts/client.py --run /private/eskip-run session "Exon-skipping region comparison"
python scripts/client.py --run /private/eskip-run quote eskip2 /private/arguments.json
python scripts/client.py --run /private/eskip-run submit eskip2 /private/arguments.json --operation exon-panel-v1
python scripts/client.py --run /private/eskip-run resume exon-panel-v1
python scripts/client.py --run /private/eskip-run finish
```

Preserve all coordinates and model provenance in the research evidence. There is no gene lookup, chemistry optimization, off-target screen, dose-response model or percent-skipping calibration in this operation. The author repository provides checkpoint-specific precomputed test logs, but the full companion benchmark dataset was not publicly available at deployment audit. Technical inference parity is distinct from independent biological accuracy.
