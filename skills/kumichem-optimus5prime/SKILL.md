---
name: kumichem-optimus5prime
description: Score supplied25nt or50nt UTRs for checkpoint-specific ribosome load with official Optimus5Prime weights. Not full-mRNA expression, protein yield, arbitrary-length UTR optimization or chemical modification prediction.
license: MIT
---

Use the `optimus5prime` scientific tool through KumiChem MCP or the bundled standard-library API client. Both use `https://api.kumichem.ai/api` and the same authorized account, wallet and immutable scientific jobs.

Supply items with id and unambiguous sequence,1..64items. Shared checkpoint=50nt(default) requires exactly50 bases per item; checkpoint=25nt requires exactly25. U is normalized to T. Do not crop/pad a longer UTR silently, infer the UTR from a CDS, or mix lengths in one batch.

Read [API and input guide](references/api.md). Discover the current contract, quote the exact compatible batch, submit once with a stable operation key and retain its job ID. Use batch planning when a panel exceeds published limits; preserve item IDs and scientific inputs. A timeout is not permission to resubmit; recover the same operation and read the stored result. Keep credentials private and never send a customer API key to a model Cloud Run URL.

Report mrl_score and its exact score_units. Original2019 50nt main_MRL_model outputs standardized_mrl;2024 25nt model outputs mean_ribosome_load_assay_scale. Higher means more ribosome load within that checkpoint. Do not compare raw scores between checkpoints or call standardized values literal ribosome counts. No inverse scaler, chemistry, dose, protein-yield or full-construct calibration is provided.

For hosts without MCP, use scripts/client.py. Run prepare before a new task and finish after report review; retain versions.lock.json and full owned evidence. Do not update an active task's pinned package. The Skill/client is MIT; server model resources retain their upstream licenses recorded in model provenance.
