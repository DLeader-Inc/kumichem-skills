# Natural-language requests

Accept the researcher’s plain-language request. Translate it into the discovered API schema internally; do not require the researcher to write a machine-format payload. Use the host Agent’s planning and model for interpretation, while scientific API calls retain their quoted credit usage. These are editable examples, not hard-coded study requirements.

## Sequence search only

Please search the oligonucleotide AGCAGGTCATAGTGGT, written from 5-prime to 3-prime, against both the human GENCODE mature RNA and precursor RNA references. Allow at most 3 total edits, counting mismatches and gaps together. Treat MAP4K1, Ensembl gene Ensembl:ENSG00000104814, as the intended target and exclude its matching transcripts from the off-target count; do not add any other intended accession. Use the standard indexed count-only search and call this query map4k1_example. Return the complete complementary match counts for each library, without alignment records. Explain that potential complementary matches do not prove biological off-target activity.

Editable settings: Oligonucleotide sequence, Reference species and libraries, Maximum total edits, Intended gene.

## Sequence search · exact guide segment

Please search the 7-nucleotide RNA seed AUUCCUU, written from 5-prime to 3-prime, against human RefSeq RNA. Call it seed_2_8. Use zero mismatches and no gaps; do not expand the search to nonzero edits for this short sequence. Exclude intended TTR matches, including accession NM_000371.4. Return complementary off-target counts only, without individual hits. This is an editable seed example, not a complete siRNA or an experimentally validated off-target result.

Editable settings: Seed sequence, Reference species, Search tolerance, Intended gene, Intended accession.

## RefSeq RNA specificity · mismatches only

Please search the siRNA guide ACUUUGACCAUCAGAGGAC, written from 5-prime to 3-prime, against human RefSeq RNA with at most 3 substitutions and no gaps. Name it TTR_guide. Exclude intended TTR matches, including accession NM_000371.4, and return complete complementary off-target counts only. Do not return individual hits or call these counts measured biological off-target activity.

Editable settings: Guide sequence, Mismatch limit, Reference species, Intended gene, Intended accession.
