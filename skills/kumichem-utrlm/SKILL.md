---
name: kumichem-utrlm
description: Predict reporter mean ribosome load for supplied unmodified50nt UTRs using the official UTR-LM single-fold task checkpoint. Not other TE/expression heads, an ensemble or modified-mRNA efficacy.
license: MIT
---

Use the `utrlm` scientific tool through KumiChem MCP or the bundled standard-library API client. Both use `https://api.kumichem.ai/api` and the same authorized account, wallet and immutable scientific jobs.

Supply items with unique id and exactly50nt unambiguous A/C/G/T/U sequence,1..16items. U is normalized to T. No cropping/padding, gene lookup or UTR inference from CDS. Use the same50nt UTR inputs for an explicitly labeled comparison with Optimus50nt.

Read [API and input guide](references/api.md). Discover the current contract, quote the exact compatible batch, submit once with a stable operation key and retain its job ID. Use batch planning when a panel exceeds published limits; preserve item IDs and scientific inputs. A timeout is not permission to resubmit; recover the same operation and read the stored result. Keep credentials private and never send a customer API key to a model Cloud Run URL.

Report mrl_score on mean_ribosome_load_assay_scale, higher_more_ribosome_load. This is the author SISS unmodified MRL fold0 checkpoint with LabelScalerFalse/LabelLog2False and BOS pooling. It is not the10-fold ensemble or a translation-efficiency/expression head. Optimus50nt standardized scores use a different scale: compare ranks only with an appropriate evaluation, not raw score magnitude. Chemistry and dosage are not modeled.

For hosts without MCP, use scripts/client.py. Run prepare before a new task and finish after report review; retain versions.lock.json and full owned evidence. Do not update an active task's pinned package. The Skill/client is MIT; server model resources retain their upstream licenses recorded in model provenance.
