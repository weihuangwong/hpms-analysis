#!/usr/bin/env python3
"""
Analyze schema consistency across all states.
Identifies common, partial, and unique fields.
Outputs: field_analysis.json
"""

import json
import os
from collections import defaultdict

# Use paths relative to the project root
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHEMA_PATH = os.path.join(PROJECT_ROOT, 'output', 'schema_analysis.json')
OUTPUT_PATH = os.path.join(PROJECT_ROOT, 'output', 'field_analysis.json')

def main():
    with open(SCHEMA_PATH, 'r') as f:
        schemas = json.load(f)

    # Collect all unique fields and which states have them
    field_states = defaultdict(set)
    for state, info in schemas.items():
        for field in info['fields']:
            field_states[field].add(state)

    total_states = len(schemas)
    print(f"Total states: {total_states}")
    print(f"Total unique field names: {len(field_states)}")

    # Categorize fields
    common_fields = []  # Present in all states
    partial_fields = []  # Present in some states
    unique_fields = []  # Present in only one state

    for field, states in sorted(field_states.items()):
        count = len(states)
        if count == total_states:
            common_fields.append(field)
        elif count == 1:
            unique_fields.append((field, list(states)[0]))
        else:
            partial_fields.append((field, count, states))

    print(f"\n=== COMMON FIELDS (present in all {total_states} states): {len(common_fields)} ===")
    for field in common_fields:
        print(f"  {field}")

    print(f"\n=== PARTIAL FIELDS (present in some states): {len(partial_fields)} ===")
    for field, count, states in sorted(partial_fields, key=lambda x: -x[1]):
        missing = set(schemas.keys()) - states
        print(f"  {field}: {count} states (missing in: {', '.join(sorted(missing))})")

    print(f"\n=== UNIQUE FIELDS (present in only one state): {len(unique_fields)} ===")
    for field, state in sorted(unique_fields, key=lambda x: x[1]):
        print(f"  {field}: only in {state}")

    # Save analysis results
    analysis = {
        'common_fields': common_fields,
        'partial_fields': [(f, c, list(s)) for f, c, s in partial_fields],
        'unique_fields': unique_fields,
        'field_coverage': {f: list(s) for f, s in field_states.items()}
    }
    with open(OUTPUT_PATH, 'w') as f:
        json.dump(analysis, f, indent=2)

    print(f"\nField analysis saved to {OUTPUT_PATH}")

if __name__ == '__main__':
    main()
