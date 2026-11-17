# Production-style ASO reports and figures

This is the presentation contract for complete studies, layered onto the accepted scientific workflow. It reuses the current Web Agent's report layout and figure intent. It does not change candidate counts, scoring formulas, endpoint applicability, search rules, thresholds or recommendation decisions. Source hashes and the frozen CSS are recorded in `report-presentation-provenance.json`. Do not import the production server to render a local report: that entry point has storage and service side effects.

## PDF and editable Word layout

Use `assets/report.css` for PDF/HTML. It copies the production CSS verbatim: A4; 20 mm top/bottom and 15 mm left/right margins; Helvetica/Arial 11 pt body with line-height 1.5; blue 17 pt title and 14 pt section headings; 12 pt subsections; 9 pt tables, blue/white header and alternating pale-blue rows; equal-width code/sequence fonts; images bounded to the text width. Preserve font fallback for the report's language and symbols.

Production wide-table thresholds are 5 columns→8.5 pt, 7→7.5 pt, 10→6.5 pt and 13→5.5 pt, with compact cell padding. These are the existing layout rules, not permission to make an unreadable table: split a very wide comparison into focused tables or a supporting CSV when needed, preserving every required value. Repeat table headers on page breaks and keep headings with following content. Export figures at adequate resolution or as vector graphics. Different renderers may paginate differently; inspect the actual export rather than claiming byte-identical production PDFs.

`scripts/render_report.py --source <run>/report.md --output <run>/report.pdf --html <run>/report.html --manifest <run>/document-export.json` is an optional local helper for the host agent. It uses local Markdown and WeasyPrint packages, embeds existing study-local images, applies the same table thresholds before rendering, and records hashes/pages. It does not install dependencies, contact services, generate missing figures or review scientific meaning. Its result still requires host visual inspection. The host may use another available local renderer with the same CSS. Do not ask users to run these commands themselves.

For requested Word output, use editable paragraphs/tables with equivalent A4 margins, fonts, heading sizes/colors, table header/row shading and embedded figures. Preserve monospace sequence blocks, captions, references and the same scientific content. Avoid compressing a 13-column table into illegible editable cells; use focused tables. For a Word library that does not embed SVG, locally convert each figure to a high-resolution PNG while retaining the original SVG. Word is not an image-only PDF placed in a `.docx` container.

## Decision figures

Generate these views from the canonical candidate/evidence files after final selection, using the same final candidate IDs in every view. The pool and final counts are the actual accepted hyperparameters, not fixed 100/5 constants.

1. **Candidate landscape** (`candidate_landscape`): show the full screened pool across transcript positions and its declared Rule-based score, highlighting final recommendations. This shows where the selected designs sit within the search space. Label the score method/scale and actual cohort size.
2. **Rule-based score breakdown** (`rule_based_score_breakdown`): show finalist component point contributions and declared bonuses/penalties separately. Use actual stored components and their defined weights; do not reconstruct missing values from the final score, normalize away missing evidence or substitute learned activity/toxicity for a rule-based component.
3. **Transcript binding-site map** (`target_binding_sites`): show the transcript scale and the final ASO target intervals, IDs, regions where supported, and target/ASO strand directions. Avoid overlapping labels; use separate rows for nearby sites. Coordinates must derive from the stored coordinate contract.
4. **Activity comparison** (`activity_comparison`), only when supported numeric activity predictions exist: compare the final candidates on a separate, correctly labelled model/assay scale with its dose, delivery and applicability context. Do not put activity and the Rule-based score on a shared axis or imply clinical potency. If numeric activity is unavailable, omit this panel with a reason.

These views are requirements when their scientific inputs apply and exist. A user-selected workflow with no declared rule-based scoring method must not acquire invented scores merely to draw the first two panels. Keep the binding-site map, explain the unavailable score dimensions and record the scoring panels as not applicable with the method-specific reason. If an applicable required panel lacks evidence or cannot be rendered, mark it missing/failed with a reason rather than treating it as complete. Never conceal a missing panel by showing an empty decorative chart. Discuss any proposed extra scientific calculation with the accepted scope/budget rules; formatting does not authorize it.

Use monospace font for all plots (for Matplotlib, `plt.rcParams['font.family'] = 'monospace'` before plotting; use equivalent SVG text styles). Prefer separate, A4-readable figures over a crowded multi-panel page. Each figure must answer a distinct decision question, have units, axes/legend where relevant, a descriptive caption and an interpretation in the report. Every plotted number must come from the same canonical evidence as the tables. Record each figure's ID, path, hash, source/field, candidate cohort and completed/not_applicable/missing/failed status in the artifact inventory.

Embed each completed figure using its actual returned/local path, such as `![Candidate positions and declared Rule-based score, with final designs highlighted](figures/candidate_landscape.svg)`. A filename, link-only inventory or prose “Figure 1” entry is not an embedded image. Verify images survive PDF/Word export. Do not embed the same figure repeatedly under several headings.

Keep detailed ViennaRNA/RNA-FM structure records and reactivity evidence locally. Include a structural graphic when it is readable and useful; do not turn dot-bracket strings into pictures. Do not manufacture an RNA-FM structure from reactivity, or claim 3D from secondary structure. Toxicity endpoints, units, directions, applicability and reference bands belong in clear tables. Do not add radar charts, endpoint execution/count charts, structure-status charts or repetitive accessibility/coverage panels just to demonstrate tool completion.

## Sequence profiles and complete narrative

Every final candidate gets a headed profile with exact chemistry, conditions, coordinate convention, evidence, rationale and limitations. Derive the following three-line monospace display from the recorded candidate (the sequence values below are placeholders, not a design):

```text
Target RNA    5′-<binding site>-3′
ASO           3′-<antiparallel aligned ASO>-5′
ASO sequence: 5′-<canonical synthesis sequence>-3′
```

The first two strands must align complementarily; two sequences both printed 5′→3′ are not a duplex. State sequence orientation in plot labels too. Preserve machine coordinates unchanged in JSON/CSV. For reader-facing profiles, explicitly label the convention; the production convention displays a stored zero-based half-open `[start,end)` interval as `start–(end-1) (0-based inclusive)`. Verify `display_end - display_start + 1 == oligo_length`. If the accepted workflow instead requires 1-based presentation, label it and convert consistently; never change the underlying coordinates or mix conventions silently.

The PDF/Word must contain the integrated report, not a summary pointing to Markdown: executive conclusion; target/mechanism/chemistry rationale; methods/parameters/provenance; full selected-candidate summary and profiles; the declared scoring method/components where applicable; activity, specificity, structure and separate endpoint evidence with units/directions/applicability; chemistry-variant comparisons where performed; limitations/counterevidence; prioritized next experiments; and claim-mapped references plus the embedded decision figures. Explain absent/inapplicable evidence honestly. Keep execution ledgers, full unselected tables, raw JSON, hashes and machine paths in supporting files rather than bloating the narrative.

In References, use bold **Supports:** and **Evidence:** labels to distinguish the claim supported from the evidence and its limits. Preserve citation text, numbering, DOI/URLs and scientific content. Formatting must not manufacture sources or strengthen model claims. These labels can be authored directly by the host; the production-only formatting function is not required locally.

Before delivery, check the actual PDF/Word against this figure inventory and the reviewed report: all applicable panels embedded and readable; final IDs/sequences/numbers consistent; complete candidate profiles; no clipping/missing fonts; correct units, directions, captions and citations. Record presentation failures separately from scientific success and from independent semantic-review status. Use [report formats](report-formats.md) for file integrity, export hashes and final links.
