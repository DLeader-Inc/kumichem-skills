# API use

For inputs in the same authorized account and research attempt, prefer one quoted batch when the current schema supports it and the shared options match. Follow the advertised batch limits, retain each input's ID and requested seed where supported, and reconcile each returned item status. Keep the original operation key and observe accepted jobs by ID.

All commands below are for the host agent, not instructions the researcher must type. Substitute the actual installed Skill and a private run directory. Use the user’s private credentials JSON; never put its key in a command or prompt.

1. `python3 <skill>/scripts/client.py --run <run> --config <private-json> prepare`
2. Inspect `schema ribodiffusion`; confirm availability, supported input and scientific scope.
3. Create/recover `session "RiboDiffusion RNA inverse folding"`.
4. Write the scientific request locally and `quote ribodiffusion <request.json>`.
5. `submit ribodiffusion <request.json> --operation <stable-operation-name>`.
6. `resume <stable-operation-name>` until terminal. Full evidence stays on disk; the console result is concise.
7. Interpret the evidence and `finish` after task/report review.

## Structure request example

“Use RiboDiffusion RNA inverse folding to design 4 RNA sequences for the RNA chain in my supplied PDB, keep the other chains fixed, and compare the resulting sequences. Ask me to choose the chain if the structure contains more than one RNA chain.”

Discover the deployed schema before constructing the request. Upload/read the actual supplied structure using its supported input contract; never invent a local server path or arbitrary download URL.
## Complete request from an actual input file

Confirm the real chain ID first; A is an editable example, not a chain inferred from the filename. The host agent writes the API JSON from the supplied PDB:

```python
import json
from pathlib import Path
request = {'items': [{'id':'rna_design','structure_pdb':Path('input.pdb').read_text(),'chain_ids':['A'],'number_of_sequences':4,'conditional_scale':0.4,'dynamic_threshold':False,'sampling_steps':50,'seed':1}]}
Path('request.json').write_text(json.dumps(request))
```

The tool returns candidate sequences and their recovery fractions, exact controls, pinned checkpoint/source and RNA-only conditioning. It does not generate an independently folded structure. Inputs must contain one selected16–300nt canonical RNA chain; at most4 items and2400 designed nucleotide work units per batch. Quotes include the actual minimum GPU service charge. A single input still uses the same batch interface.
