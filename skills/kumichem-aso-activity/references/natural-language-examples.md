# Natural-language requests

Accept the researcher’s plain-language request. Translate it into the discovered API schema internally; do not require the researcher to write a machine-format payload. Use the host Agent’s planning and model for interpretation, while scientific API calls retain their quoted credit usage. These are editable examples, not hard-coded study requirements.

## ASO activity for supplied designs

Please predict RNase H gapmer activity for the 16-nucleotide ASO AGCAGGTCATAGTGGT, written from 5-prime to 3-prime, and name it ASO_0000101_16. Use LNA at the first three and last three nucleotides, a central ten-nucleotide DNA gap, and phosphorothioate linkages throughout. The target gene is human MAP4K1.

Use this RNA context, also from 5-prime to 3-prime: CCCAGGGAUGGACGUCGUGGACCCUGACAUUUUCAAUAGAGACCCCCGGGACCACUAUGACCUGCUACAGCGGCUGGGUGGCGGCACGUAUGGGGAAGUCUUUAAGGCUCGAGACA.

For this recorded computational example, use 200 nM and the model delivery category Other. Other means the delivery metadata is unspecified, not a recommended experimental delivery protocol. Leave the cell line unspecified. Check the model-supported dose and chemistry before running; do not change them or raise the dose to reach a target. Return the activity prediction with its applicability limits, save the evidence, and do not run a full ASO-design study.

Editable settings: ASO sequence, Sugar pattern, Gap length, Backbone, Target gene, RNA context, Model dose, Model delivery category.
