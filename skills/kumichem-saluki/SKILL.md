---
name: kumichem-saluki
description: Predict relative natural mRNA stability with the official single human Saluki checkpoint. Use for supplied annotated mature transcripts, not half-life hours, chemically modified mRNA efficacy or ASO/siRNA activity.
license: MIT
---

Use the `saluki` scientific tool through KumiChem MCP or the bundled standard-library API client. Both use `https://api.kumichem.ai/api` and the same authorized account, wallet and immutable scientific jobs.

Supply the complete mature transcript in transcript sense with explicit zero-based half-open cds_start/cds_end and positive exon_lengths in transcript order summing to its length. The CDS length must be divisible by three. An explicitly intronless construct uses exon_lengths=[sequence_length]. Do not invent splice/CDS annotations or submit a CDS fragment as a complete mature transcript. Limits:8items,12288nt/item,49152totalnt; no truncation. U is normalized to T.

Read [API and input guide](references/api.md). Discover the current contract, quote the exact compatible batch, submit once with a stable operation key and retain its job ID. Use batch planning when a panel exceeds published limits; preserve item IDs and scientific inputs. A timeout is not permission to resubmit; recover the same operation and read the stored result. Keep credentials private and never send a customer API key to a model Cloud Run URL.

Report stability_score, score_units=unitless_consensus_stability and direction=higher_more_stable. half_life_hours is null. The served official human f0_c0/head0 checkpoint is one model, not the published50-model ensemble. Natural mammalian transcript training does not calibrate modified therapeutic constructs, delivery, dose or absolute hours.

For hosts without MCP, use scripts/client.py. Run prepare before a new task and finish after report review; retain versions.lock.json and full owned evidence. Do not update an active task's pinned package. The Skill/client is MIT; server model resources retain their upstream licenses recorded in model provenance.
