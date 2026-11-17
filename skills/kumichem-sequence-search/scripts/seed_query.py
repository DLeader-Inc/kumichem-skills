#!/usr/bin/env python3
"""Extract a guide segment locally; prepare zero-edit arguments only with a supported schema.

No credentials, HTTP requests or scientific jobs are used by this helper.
"""
import argparse
import json
from pathlib import Path


def extract_seed(guide_sequence, start=2, end=8):
    """Guide coordinates are 1-based inclusive; retain its 5′→3′ orientation."""
    if not isinstance(guide_sequence, str):
        raise ValueError('Guide must be text')
    guide = guide_sequence.strip().upper().replace('T', 'U')
    if set(guide) - set('ACGU') or not guide:
        raise ValueError('Guide requires unambiguous ACGTU bases')
    if type(start) is not int or type(end) is not int or not 1 <= start <= end <= len(guide):
        raise ValueError('Invalid 1-based inclusive seed coordinates')
    seed = guide[start - 1:end]
    if not 6 <= len(seed) <= 9:
        raise ValueError('This seed helper supports 6..9 nt segments')
    return seed


def supported_schema(document, length):
    if not isinstance(document, dict):
        return False
    schema = document.get('input_schema', document)

    def resolve(value):
        seen = set()
        while '$ref' in value:
            reference = value['$ref']
            if not reference.startswith('#/') or reference in seen:
                raise ValueError('Unsupported schema reference')
            seen.add(reference)
            value = schema
            for part in reference[2:].split('/'):
                value = value[part.replace('~1', '/').replace('~0', '~')]
        return value

    try:
        props = schema['properties']
        item = resolve(resolve(props['items'])['items'])
        sequence = resolve(item['properties']['sequence'])
        minimum, maximum = sequence['minLength'], sequence['maxLength']
        radius = resolve(props['max_errors'])
        required = {'items', 'databases', 'max_errors', 'count_mode', 'summary_only',
                    'intended_gene_ids', 'intended_accessions'}
        return (type(minimum) is int and type(maximum) is int and minimum <= length <= maximum
                and required <= props.keys()
                and radius['minimum'] <= 0 <= radius['maximum']
                and 'indexed' in props['count_mode']['enum']
                and props['summary_only']['type'] == 'boolean')
    except (KeyError, TypeError, ValueError):
        return False


def prepare(guide, start=2, end=8, schema=None, intended_gene_ids=()):
    seed = extract_seed(guide, start, end)
    result = {'status': 'extracted_only_not_submitted', 'guide_5_to_3': guide.strip().upper().replace('T', 'U'),
              'coordinates': {'start': start, 'end': end, 'convention': '1_based_inclusive'},
              'seed_5_to_3': seed, 'seed_length': len(seed),
              'canonical_7mer': start == 2 and end == 8, 'network_calls': 0, 'scientific_jobs_submitted': 0}
    if schema is not None:
        if not supported_schema(schema, len(seed)):
            raise ValueError('Configured batch API schema does not confirm this short zero-edit request; no submission or argument workaround is allowed')
        result['status'] = 'prepared_not_submitted'
        result['api_arguments'] = {
            'items': [{'id': f'guide_{start}_{end}', 'sequence': seed}],
            'databases': ['hs_gencode_mature'], 'max_errors': 0,
            'count_mode': 'indexed', 'summary_only': True,
            'intended_gene_ids': list(intended_gene_ids), 'intended_accessions': []}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--guide', required=True)
    parser.add_argument('--start', type=int, default=2)
    parser.add_argument('--end', type=int, default=8)
    parser.add_argument('--schema', type=Path, help='Saved current sequence_search discovery JSON')
    parser.add_argument('--intended-gene', action='append', default=[])
    parser.add_argument('--output', type=Path, help='Local extraction/provenance JSON')
    parser.add_argument('--arguments-output', type=Path, help='API arguments only; requires --schema')
    args = parser.parse_args()
    if args.arguments_output and not args.schema:
        parser.error('--arguments-output requires --schema')
    if args.output and args.arguments_output and args.output.resolve() == args.arguments_output.resolve():
        parser.error('Provenance and API argument outputs require separate paths')
    try:
        schema = json.loads(args.schema.read_text()) if args.schema else None
        result = prepare(args.guide, args.start, args.end, schema, args.intended_gene)
    except (ValueError, OSError) as error:
        parser.exit(2, str(error) + '\n')
    for path, content in ((args.output, result), (args.arguments_output, result.get('api_arguments'))):
        if path:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(content, indent=2) + '\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
