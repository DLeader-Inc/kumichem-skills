# KumiChem Skills

[中文说明](README.zh-CN.md) · [Install](SETUP.md) · [Examples](docs/examples.md) · [License scope](LICENSE)

Use RNA tools and complete research workflows from **Codex, Claude Code or another
Agent Skills host**. Your agent controls the conversation, memory and local
research files. KumiChem supplies authenticated APIs for the scientific tools and
models, plus optional hosted research execution.

**Install the whole suite once. Use one tool or combine them as your task needs.**
No local GPU, model weights or model-provider SDK is required for API calls. The
Python client uses the standard library; optional local calculations and document
export have separately documented dependencies.

## Install with your agent

Copy this into Codex or Claude Code:

> Read https://github.com/DLeader-Inc/kumichem-skills/blob/main/SETUP.md and install
> the complete KumiChem Skills suite for this agent. Preserve existing credentials,
> local edits and running studies. Ask me for the path to my private configuration
> if a connection needs to be set up; never ask me to paste my API key.

Register and create your own API key at [KumiChem API & Skills](https://www.kumichem.ai/api-skills).
GitHub installation is free. Cloud calls require your own account and available
credits. The host subscription/token cost is separate; delegating to the hosted
Agent has its own model and tool charges. Discover the current quote before work.

<details><summary>Agent-operated installation options</summary>

Claude Code marketplace:

```text
/plugin marketplace add DLeader-Inc/kumichem-skills
/plugin install kumichem-skills@kumichem
```

Codex marketplace:

```text
codex plugin marketplace add DLeader-Inc/kumichem-skills
codex plugin add kumichem-skills@kumichem
```

The repository is also discoverable by standard Skills installers. Install the
complete collection rather than asking the researcher to choose individual
packages. Website-managed installations can use the standard-library connect.py
installer described in SETUP.md. API credentials are configured separately from
plugin installation.

</details>

## Start with a task

> Use KumiChem to predict the secondary structure of RNA GGGAAACCC. Save the
> returned structure and explain which method was used.

> Search my 20-nt ASO against human mature and precursor RNA with edit distance
> at most three. Return counts only unless I ask to inspect individual alignments.

> Compare activity predictions for my supplied gapmer chemistry variants. Check
> supported sugar, backbone, dose and delivery conditions before submitting.

For complete research, invoke the relevant ASO, siRNA or mRNA Skill and specify
the target and constraints. Interactive mode asks for consequential missing
choices. Replay pins an identified method and inputs; it must disclose retired
components rather than claiming an exact reproduction after substituting them.
Full studies deliver PDF by default, Word when requested or as the documented
fallback, with source evidence and review records. See the template license below.

## Included capabilities

New mRNA tools: Saluki relative stability (annotated full transcript, unitless),
Optimus5Prime25/50nt UTR MRL (checkpoint-specific scales), Orthrus+MLM6-track
embeddings (explicit CDS/splice tracks), and UTR-LM unmodified50nt single-fold
MRL. These do not establish modified-base efficacy or calibrated protein yield.


| Skill | Useful for |
|---|---|
| `kumichem-aso-activity` | Activity predictions for supplied RNase H gapmers and chemical variants |
| `kumichem-sequence-search` | Human mature/pre-mRNA complementarity counts; optional bounded alignments |
| `kumichem-rna-structure` | Supplied-sequence secondary structure and explicit context windows |
| `kumichem-sirna-candidates` | siDirect rule-based candidate evidence |
| `kumichem-mrna-cds-optimize` | Independent synonymous CDS optimization with real folding feedback |
| `kumichem-oligo-design` | Sequence QC, candidate windows, chemistry notation and seed/contiguous scans |
| `kumichem-target-safety` | GWAS positional associations and gnomAD gene constraint |
| `kumichem-dna-optimize` | Explicit DNA/CDS constraints using hosted DNA Chisel |
| `kumichem-rna-probing` | Experimental SHAPE/DMS FASTQ processing and coverage QC |
| `kumichem-orthrus` | Mature mRNA representations with the official Orthrus checkpoint |
| `kumichem-na-mpnn` | Structure-conditioned RNA/DNA sequence design |
| `kumichem-structrfm` | RNA features and secondary-structure predictions |
| `kumichem-ribodiffusion` | RNA sequence generation from a supplied 3D backbone |
| `kumichem-mrnabert` | mRNA embeddings with explicit UTR/CDS tokenization |
| `kumichem-derna` | Protein-to-synonymous-RNA design with its declared MFE/CAI objective |
| `kumichem-rhodesign` | RNA inverse folding from a supplied 3D structure |
| `kumichem-clinaso` | RNase H preference, mapped SNP overlap and supplied-ortholog evidence |
| `kumichem-eskip2` | Score supplied exon-skipping ASO target regions with eSkip2 |
| `kumichem-aso-gapmer` | Complete interactive/replay RNase H gapmer ASO research |
| `kumichem-sirna-research` | Complete interactive/replay siRNA research |
| `kumichem-mrna-research` | Complete interactive/replay coding-mRNA research without LinearDesign |
| `kumichem-skills-v3` | API discovery, atomic composition, interactive ledgers and hosted Agent delegation |

Discover live availability and input schemas; an installed Skill does not grant
access to every model or to hosted research. Model outputs have endpoint-specific
units, directions and applicability. Toxicity and activity ranking do not become
absolute safety or efficacy guarantees. Search counts represent potential
complementarity, not experimentally established off-target activity.

## Licenses and commercial use

**Single-tool Skills, clients and Python helper code are MIT.** Commercial use of
those components is allowed. **Complete research instructions and template
documents are CC BY-NC 4.0**, including the three complete-workflow SKILL.md files,
replay methods and historical template snapshots. Their commercial use requires a
separate DLeader grant. Code in the same folders remains MIT. Buying API credits
does not by itself license the noncommercial templates for commercial use.

Read [LICENSE](LICENSE), [licensing.json](licensing.json) and the individual package
manifests. This is a mixed-license distribution, not an entirely permissive
open-source bundle. [NOTICE.md](NOTICE.md) describes separately installed/hosted
dependencies. Model weights and server implementations are not distributed here.
Hosted execution is governed by the service's terms and account permissions.

## Versions, privacy and support

Website copies quietly check compatible suite updates daily between tasks.
Git checkouts, Skills CLI installs and plugin installs use their original manager; the
API updater never overwrites them. Automatic plugin updates depend on the host's
settings. Ongoing tasks keep their version locks and accepted-job origins. Local
edits and incompatible scientific changes require review, not forced replacement.

Credentials stay in a private file/environment. Necessary scientific inputs are
sent to the configured API; local memory is owned by the host. Hosted Agent
delegation uses the service's storage policy. See [privacy](PRIVACY.md) and
[service terms](https://api.kumichem.ai/api/terms).

Report client/installation issues in [GitHub Issues](https://github.com/DLeader-Inc/kumichem-skills/issues).
For commercial template licensing contact [DLeader](https://www.dleader.co.jp/).

Maintainers can validate this distribution with `python3 scripts/validate.py` and
build deterministic archives with `python3 scripts/build_release.py`. The tests
exercise local HTTP fixtures and installation boundaries without a paid study.
