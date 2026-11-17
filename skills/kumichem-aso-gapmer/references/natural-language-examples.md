# Natural-language requests

Accept the researcher’s plain-language request. Translate it into the discovered API schema internally; do not require the researcher to write a machine-format payload. Use the host Agent’s planning and model for interpretation, while scientific API calls retain their quoted credit usage. These are editable examples, not hard-coded study requirements.

## Interactive · ASO

Please help me design RNase H gapmer ASOs interactively using the complete installed ASO research workflow. My target gene is not yet chosen. My species is human. My sugar and backbone chemistry is not yet chosen; ask me to confirm these rather than assuming MOE or LNA.

As editable starting numbers, I am considering 100 initial candidates, specificity searches for 20 candidates, and five research recommendations. Confirm the transcript and isoforms, chemistry, model-supported dose and delivery, any inhibition goal, these counts and my credit budget before costly calls. Do not invent missing experimental conditions or raise the dose to force a result.

For a human target, assess both mature and precursor RNA with at most 3 total edits unless I choose otherwise. Return complete counts only, unless I explicitly ask to inspect hit details. Treat activity and toxicity as ranking or supporting evidence within their applicability domains.

Keep the evidence and work locally. Deliver a complete PDF report, candidate table, full sequences, structures, figures and a review/repair record; provide Word if I request it. Explain unmet goals, distinguish exploratory recommendations from qualified leads, and record elapsed time, API calls, credits and measurable host tokens.

Editable settings: Target gene, Species, Chemistry, Initial candidates, Candidates to search, Recommendations, Maximum total edits.

## Replay · ASO

Please reproduce the recorded human MAP4K1 LNA gapmer study using the installed complete ASO workflow. Use RefSeq NM_007181.6 and 16-nucleotide gapmers with LNA wings of three nucleotides, a ten-nucleotide DNA gap, and phosphorothioate linkages throughout. Generate 40 initial candidates, search 15 against both human mature and precursor RNA with at most 3 total edits, exclude intended Ensembl gene ENSG00000104814, and aim for five exploratory recommendations.

The recorded activity setting was 200 nM, delivery category Other, and 50-nucleotide RNA flanks. Other represents missing delivery metadata, not a recommended protocol. The research inhibition goal was above 60 percent, not a guarantee. Do not increase the dose, relax criteria, or invent applicability to achieve it.

Use exact interval counting and return complete verified counts without alignment records unless I explicitly request details. Preserve the original scientific evidence and versions; identify any incompatibility. Deliver the complete PDF, full sequences, candidate table, structures, figures, raw evidence and review record. Keep unmet goals visible and record time, API calls, credits and measurable host tokens.

Editable settings: Target gene, Reference accession, Chemistry, Initial candidates, Candidates to search, Search tolerance, Model dose, Inhibition research goal.

## RNA binding energy

Please calculate the unmodified-RNA binding energy for the oligonucleotide AGCAGGTCATAGTGGT against the RNA target context below. Both sequences are written from 5-prime to 3-prime; convert DNA T to RNA U when required by the tool.

Target RNA: CCCAGGGAUGGACGUCGUGGACCCUGACAUUUUCAAUAGAGACCCCCGGGACCACUAUGACCUGCUACAGCGGCUGGGUGGCGGCACGUAUGGGGAAGUCUUUAAGGCUCGAGACA.

Use RNAhybrid with its human 3-prime UTR background setting. Return the actual energy and save the evidence. Do not interpret this as modified-chemistry melting temperature or inhibition, and do not start a design study.

Editable settings: Query sequence, Target RNA, Background setting.

## RNA binding sites

Please find RNAhybrid binding sites for the oligonucleotide AGCAGGTCATAGTGGT on the RNA target CCCAGGGAUGGACGUCGUGGACCCUGACAUUUUCAAUAGAGACCCCCGGGACCACUAUGACCUGCUACAGCGGCUGGGUGGCGGCACGUAUGGGGAAGUCUUUAAGGCUCGAGACA. Read both sequences from 5-prime to 3-prime and convert T to U if needed. Use the human 3-prime UTR background setting and return at most 5 binding sites, including their positions and actual energies. Save the full evidence and keep these unmodified-sequence predictions separate from measured activity or chemically modified melting temperature.

Editable settings: Query sequence, Target RNA, Maximum sites, Background setting.

## RNA reactivity prediction

Please predict chemical-mapping reactivity for the RNA sequence GGGAAACCC, written from 5-prime to 3-prime, and name it rna_example. Use RibonanzaNet with flip augmentation enabled. Report the 2A3 and DMS predictions separately and save all per-base values. Explain that reactivity is an accessibility proxy, not a measured assay or calibrated base-pair probability. Do not run a complete design workflow.

Editable settings: RNA sequence, Augmentation setting.

## Oligonucleotide toxicity

Please evaluate the LNA neurotoxicity assay score for the 16-nucleotide gapmer AGCAGGTCATAGTGGT, written from 5-prime to 3-prime, and name it lna_variant. Its first three and last three nucleotides are LNA sugars, its central ten nucleotides are DNA, and every internucleotide linkage is phosphorothioate. Construct the required chemical notation internally from this description; do not ask me to write a chemical-format payload.

Show the strongest contributing descriptor and one reference neighbour. Do not generate additional chemical variants or an extra agent prompt. Explain the actual assay units and score direction from the current model evidence. Treat this result as ranking evidence within the supported chemistry, not an absolute safety threshold or a prediction of ASO activity.

Editable settings: Sequence, Sugar pattern, DNA gap, Backbone, Assay, Evidence detail.

## Retrieve an RNA transcript

Please retrieve the RefSeq RNA transcript for human MAP4K1. Return the resolved accession with its version, the sequence length, and a downloadable complete FASTA sequence. If there is an important isoform ambiguity, explain it rather than silently choosing an unrelated transcript. This is sequence retrieval only; do not start ASO design.

Editable settings: Target gene, Species.

## Gene annotation

Please retrieve Ensembl annotation for the human gene MAP4K1 on the GRCh38 reference assembly. Summarize the gene, transcript and exon information and save the complete annotation evidence. Do not design candidates or treat genomic coordinates as transcript coordinates without mapping them.

Editable settings: Target gene, Reference assembly.

## Biomedical literature search

Please search Europe PMC using the phrase “LNA gapmer antisense oligonucleotide” and return up to 5 papers. Show titles, publication years and available identifiers, with enough context to judge relevance. Save the search evidence, but do not claim that a title alone proves a mechanism and do not start an ASO-design study.

Editable settings: Literature source, Search phrase, Number of papers.

## Public web search

For my oligonucleotide research, please search public webpages using the phrase “LNA gapmer antisense oligonucleotide”. Return up to 3 results in English, with their titles and source links. Save the evidence and explain any retrieval failure. This is a supporting scientific web search, not a full research or design task.

Editable settings: Search phrase, Number of results, Language.

## Retrieve a paper PDF

As supporting literature for my oligonucleotide research, please retrieve the available open-access PDF for PubMed Central article PMC9221153. Save the actual downloadable PDF and identify its source. If the paper is unavailable, report that; do not substitute a different article or pretend an abstract is the complete paper.

Editable settings: Article accession.

## Retrieve paper supplements

For my oligonucleotide research, please retrieve available publisher supplementary files for the article with DOI 10.1089/nat.2021.0071. Identify the source and save the actual downloadable attachments. If there are no accessible supplements, explain that without fabricating a file or treating the abstract as supplementary data.

Editable settings: Article DOI.
