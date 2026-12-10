---
name: kumichem-eskip2
description: Score explicitly supplied exon-skipping ASO target regions using the official eSkip2 DMD_44 checkpoint through KumiChem. Use for exon-skipping region prioritization, not RNase H gapmer knockdown, toxicity or calibrated skipping percentages.
license: MIT
---

Use the `eskip2` scientific tool at `https://api.kumichem.ai/api`, with the user's private Auth0-account API key. With KumiChem MCP, discover the tool, read its current contract, quote the exact inputs, submit once with a stable operation key, and recover the accepted job. MCP and this Skill use the same scientific service, identity and billing.

Read [input and API guide](references/api.md) before preparing a request. Obtain the intended transcript/exon context and explicit target intervals; do not infer transcript identity, strand or genomic coordinates. The input contains the exon with exactly 50 transcript-sense intronic nucleotides on each side. Target intervals are zero-based, half-open within that concatenated context; the service replaces those positions with N. One or two nonoverlapping intervals are supported. Do not supply already masked or ambiguous sequence, silently truncate a long exon, or reverse-complement the transcript context.

Report `positive_class_probability`, target coordinates, checkpoint and evidence handle. Higher scores prioritize target regions. A softmax score is not an experimentally calibrated skipping percentage, and cannot be compared directly with OligoAI inhibition or toxicity scores. The public main checkpoint is named `eskip2-DMD_44`; chemistry, dose, delivery, safety and new-gene calibration are not modeled. Dual-region scores do not establish a chemically specified dual-target ASO design.

For hosts without MCP, use the bundled standard-library client. Keep credentials private, quote before execution and retain accepted IDs. Keep `versions.lock.json` with results. Run `scripts/client.py --run <private-run> prepare` before a new task and `finish` after the report is reviewed; updates must not replace an active task's pinned package. Do not repeat inference to recover results already stored under an accepted operation.
