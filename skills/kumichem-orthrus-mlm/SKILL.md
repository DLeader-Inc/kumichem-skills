---
name: kumichem-orthrus-mlm
description: Extract512-dimensional mRNA embeddings with official Orthrus+MLM6-track weights and explicit CDS/splice annotations. Not the existing4-track model or a calibrated expression, stability, ASO/siRNA activity or toxicity head.
license: MIT
---

Use the `orthrus_mlm` scientific tool through KumiChem MCP or the bundled standard-library API client. Both use `https://api.kumichem.ai/api` and the same authorized account, wallet and immutable scientific jobs.

Supply complete mature transcript items with id, sequence, zero-based half-open cds_start/cds_end and positive exon_lengths in transcript order summing to sequence length. CDS length is divisible by three. Use [sequence_length] only for explicitly intronless constructs. The six channels are A,C,G,T,first base of each CDS codon,last base of each exon; do not guess annotations or substitute a four-track tensor. Limits:8items,12000nt/item,24000totalnt. Optional include_nucleotide_embeddings=true is bounded to1024totalnt. No truncation.

Read [API and input guide](references/api.md). Discover the current contract, quote the exact compatible batch, submit once with a stable operation key and retain its job ID. Use batch planning when a panel exceeds published limits; preserve item IDs and scientific inputs. A timeout is not permission to resubmit; recover the same operation and read the stored result. Keep credentials private and never send a customer API key to a model Cloud Run URL.

The official checkpoint antichronology/orthrus-mlm-6-track uses contrastive+masked-LM pretraining. Report provenance and embedding_dimension=512. A trained downstream head is required for expression, half-life or activity prediction. Default compact views omit vectors; fetch the existing full job result for analysis rather than rerunning inference. GPU startup is included in the currently quoted batch floor.

For hosts without MCP, use scripts/client.py. Run prepare before a new task and finish after report review; retain versions.lock.json and full owned evidence. Do not update an active task's pinned package. The Skill/client is MIT; server model resources retain their upstream licenses recorded in model provenance.
