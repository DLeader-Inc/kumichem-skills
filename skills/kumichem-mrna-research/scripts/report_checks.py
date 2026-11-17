"""Extracted production report checks, local files only; no safety clearance."""
import hashlib,json,re
from pathlib import Path

def format_reference_evidence_labels(report_path):
    p=Path(report_path);text=p.read_text();head=re.search(r'^#{1,6}\s+(?:References|参考文献)\s*$',text,re.M|re.I)
    if head:
        before,tail=text[:head.end()],text[head.end():]
        tail=re.sub(r'(?m)^(\s*[-*]?\s*)(?:\*\*)?(Supports|Evidence):(?:\*\*)?',r'\1**\2:**',tail)
        p.write_text(before+tail)
def build_sirna_report_evidence(candidate_table_path, transcript_fasta_path):
    """Adapt existing final CSV to report evidence, without new model calls.

    Required columns: id,start,end,sense_sequence_5to3,asymmetry_pass,
    guide_specificity_complete,passenger_specificity_complete,
    viennarna_unpaired_fraction,rnafm_unpaired_fraction. Optional safety studies
    remain MISSING. These gates describe documented research work, not safety.
    """
    import csv
    import math
    table=Path(candidate_table_path).resolve();root=table.parent
    fasta=Path(transcript_fasta_path).resolve()
    raw=fasta.read_text();headers=[s for s in raw.splitlines() if s.startswith('>')]
    if len(headers)!=1:raise ValueError('One versioned transcript FASTA required')
    match=re.search(r'\b(N[MR]_\d+\.\d+)\b',headers[0])
    if not match:raise ValueError('Versioned RefSeq accession missing from FASTA header')
    accession=match.group(1)
    sequence=''.join(s.strip() for s in raw.splitlines() if not s.startswith('>')).upper().replace('T','U')
    if not re.fullmatch('[ACGU]+',sequence):raise ValueError('Invalid transcript alphabet')
    with table.open() as handle:rows=list(csv.DictReader(handle))
    if not rows:raise ValueError('Candidate table empty')
    required=['id','start','end','sense_sequence_5to3','asymmetry_pass','guide_specificity_complete',
              'passenger_specificity_complete','viennarna_unpaired_fraction','rnafm_unpaired_fraction']
    if any(c not in rows[0] for c in required):raise ValueError('Missing CSV columns: '+','.join(c for c in required if c not in rows[0]))
    candidates=[]
    def gate(text):
        if str(text).lower() in ('true','pass'):return 'PASS'
        if str(text).lower() in ('false','fail'):return 'FAIL'
        return 'MISSING'
    for row in rows:
        start,end=int(row['start']),int(row['end'])
        core=re.fullmatch(r"(?:5['′]\s*)?([ACGTU]+)(?:\s*3['′])?",row['sense_sequence_5to3'].upper())
        if not core or not 0<=start<end<=len(sequence) or sequence[start:end]!=core.group(1).replace('T','U'):
            raise ValueError('Coordinate/sequence mismatch for '+row['id'])
        accessibility={}
        for key,column in [('viennarna_acc','viennarna_unpaired_fraction'),('rnafm_acc','rnafm_unpaired_fraction')]:
            try:value=float(row[column])
            except ValueError:continue
            if math.isfinite(value) and 0<=value<=1:accessibility[key]=value
        complete=[gate(row[c]) for c in ('guide_specificity_complete','passenger_specificity_complete')]
        candidates.append({'id':row['id'],'mrna_start_1based':start+1,'mrna_end_1based_inclusive':end,
            'thermodynamic_gate':gate(row['asymmetry_pass']),
            'full_length_off_target_gate':'PASS' if complete==['PASS','PASS'] else 'MISSING',
            'canonical_seed_gate':'MISSING','variant_gate':'MISSING',
            'accessibility_evidence':accessibility if len(accessibility)==2 else {},
            'full_length_gate_meaning':'guide/passenger search evidence documented; not off-target safety clearance'})
    normalized=root/(accession+'.fasta')
    if normalized.exists():
        existing=''.join(s.strip() for s in normalized.read_text().splitlines() if not s.startswith('>')).upper().replace('T','U')
        if existing!=sequence:raise ValueError('Existing accession FASTA conflicts')
    else:normalized.write_text('>'+accession+'\n'+sequence+'\n')
    payload={'reference':{'human':accession,'mrna_total_length':len(sequence)},'candidates':candidates,
             'source_csv':table.name,'source_csv_sha256':hashlib.sha256(table.read_bytes()).hexdigest(),
             'scope':'computational research report; no safety clearance'}
    destination=root/'candidate_validation.json'
    destination.write_text(json.dumps(payload,indent=2))
    return {'status':'completed','artifact_path':str(destination),'candidate_count':len(candidates),
            'safety_clearance':False,'remaining_qualification':['canonical seed','variants','any requested cross-species activity']}

def finalize_design_report(report_path, required_sections, required_artifacts,
                           candidate_table_path=None, expected_candidates=None):
    """Register the complete authored report with a hash-pinned delivery manifest.

    Call after writing the full scientific report and figures, before returning
    a solution. This checks headings/files/counts, not biological safety. A
    failing result lists actionable missing deliverables; repair those only.
    Sections are the template's heading labels. Artifacts use relative paths.
    Never substitute a summary or file list for the report. Do not call models.
    """
    import csv
    path = Path(report_path).resolve()
    root = path.parent
    issues = []
    try:
        format_reference_evidence_labels(str(path))
    except ValueError as error:
        issues.append(str(error))
    text = path.read_text(encoding='utf-8')
    # Exclude fenced code so a Python comment does not count as a report section.
    prose = re.sub(r'```.*?```', '', text, flags=re.S)
    headings = [h.casefold() for h in re.findall(r'^#{1,6}\s+(.+)$', prose, re.M)]
    for section in required_sections:
        if not any(str(section).casefold() in heading for heading in headings):
            issues.append('missing report section: ' + str(section))
    artifacts = []
    for name in required_artifacts:
        artifact = (root / name).resolve()
        if not artifact.is_relative_to(root) or not artifact.is_file() or artifact.stat().st_size == 0:
            issues.append('missing/invalid artifact: ' + str(name))
        else:
            artifacts.append({'path':str(artifact.relative_to(root)),
                              'sha256':hashlib.sha256(artifact.read_bytes()).hexdigest()})
    if candidate_table_path:
        table = (root / candidate_table_path).resolve()
        if not table.is_relative_to(root) or not table.is_file():
            issues.append('candidate table missing or outside report directory')
        else:
            with table.open() as handle:
                rows = list(csv.DictReader(handle))
            if expected_candidates is not None and len(rows) != int(expected_candidates):
                issues.append(f'candidate table has {len(rows)} rows; expected {expected_candidates}')
    manifest = {'schema_version':1, 'report_path':path.name,
                'report_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
                'required_sections':required_sections,'artifacts':artifacts,
                'status':'completed' if not issues else 'incomplete', 'issues':issues,
                'scientific_safety_validated':False}
    destination = root/'final_report_manifest.json'
    destination.write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    return {'status':manifest['status'],'issues':issues,'artifact_path':str(destination),
            'report_path':str(path),'report_characters':len(text),
            'scientific_safety_validated':False}
