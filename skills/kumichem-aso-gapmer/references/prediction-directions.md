# Endpoint-specific prediction directions

- ASO activity: higher predicted inhibition means greater predicted knockdown, not residual expression, safety or a calibrated probability. The inverse-standardized regression output is not clamped to 0–100.
- LNA neuronal calcium (`lna_neurotoxicity`): **lower raw FLIPR calcium-oscillation score means greater acute neurotoxicity concern** for identity-scale artifact `3b168b93854f85456dc88752ee2c712b6dc5ce7676f6f00c3f5595894d64c690`. The corrected native function reports its artifact hash, scale, native label unit and direction contract version. Historical releases reversed the direction text; preserve old payloads and disclose the interpretation correction without changing their values.
- HeLa caspase, MOE/FOB, mouse/rat ALT and mouse/rat FOB: higher means greater recorded endpoint response. ALT is IU/L after expm1 of log1p model outputs; caspase is a scaled activation label, not cell viability. These are separate assays, not a universal toxicity percentage.
- RNAhybrid energies and ViennaRNA folding energies: more negative means lower predicted free energy for the declared calculation. Folding energy, hybridization energy and modified duplex Tm are distinct.
- RibonanzaNet: higher 2A3/DMS predicted reactivity is an accessibility proxy, not an unpaired probability or efficacy score. RNA-FM returns predicted pairing/secondary structure, not thermodynamic MFE.
- Sequence matches are potential complementarity, not measured knockdown. Retrieval functions have no biological prediction direction.

Only rank supported designs within a matched endpoint/context. Toxicity remains advisory, not an automatic candidate veto or absolute safety threshold. Verify artifact and scale for new versions; do not inherit a correction for an unidentified or transformed model. The two TLR research models in broader evidence are not deployed endpoints of this service.

Evidence: Hagedorn et al., Results/Figure 3, https://doi.org/10.1089/nat.2021.0071. Read only the sections relevant to the current task; routine update output does not belong in the user query.
