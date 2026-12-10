# Requests and examples

For inputs in the same authorized account and research attempt, prefer one quoted batch when the current schema supports it and the shared options match. Follow the advertised batch limits, retain each input's ID and requested seed where supported, and reconcile each returned item status. Keep the original operation key and observe accepted jobs by ID.

Use the bundled standard-library client to discover `clinaso`, create/recover a session, quote, submit with a stable operation name, resume and finish. Commands are operated by the host agent, not the researcher. Never put API keys in commands or prompts.

“Add RNase H preference evidence to these 20-nt gapmer candidates. Keep my activity/toxicity rankings and candidate selection rules unchanged.”

```json
{"items":[{"id":"demo","operation":"rnaseh_preference","aso_sequence":"ACGTACGTACGTACGTACGT"}]}
```

“Count dbSNP157 SNV records overlapping this already mapped GRCh38 interval, and explain the coordinate convention.” The interval below is a connection example, not an ASO recommendation.

```json
{"items":[{"id":"region","operation":"snp_overlap","contig":"NC_000001.11","start_1based":10001,"end_1based":10020}]}
```

“Compare complementarity of my ASO with the supplied mouse ortholog transcript, without claiming that a partial match is experimentally effective.” Replace the synthetic transcript/reference example with an actual versioned ortholog.

```json
{"items":[{"id":"cross","operation":"cross_species","aso_sequence":"ACGTACGTACGTACGTACGT","orthologs":[{"id":"synthetic-demo","species":"synthetic","accession":"synthetic-demo-v1","sequence":"ACGUACGUACGUACGUACGU"}]}]}
```
