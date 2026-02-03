#!/usr/bin/env python3
"""
Analyze data type consistency across all states.
Identifies fields with inconsistent types.
Outputs: type_analysis.json
"""

import json
import os
from collections import defaultdict

# Use paths relative to the project root
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHEMA_PATH = os.path.join(PROJECT_ROOT, 'output', 'schema_analysis.json')
OUTPUT_PATH = os.path.join(PROJECT_ROOT, 'output', 'type_analysis.json')

def main():
    with open(SCHEMA_PATH, 'r') as f:
        schemas = json.load(f)

    # Build field -> dtype mapping per state
    field_dtypes = defaultdict(dict)
    for state, info in schemas.items():
        for field, dtype in zip(info['fields'], info['dtypes']):
            field_dtypes[field][state] = dtype

    # Check for inconsistent dtypes
    print("=== DATA TYPE CONSISTENCY ANALYSIS ===\n")

    consistent_fields = []
    inconsistent_fields = []

    for field, state_dtypes in sorted(field_dtypes.items()):
        unique_dtypes = set(state_dtypes.values())
        if len(unique_dtypes) == 1:
            consistent_fields.append((field, list(unique_dtypes)[0], len(state_dtypes)))
        else:
            inconsistent_fields.append((field, state_dtypes))

    print(f"Fields with CONSISTENT types: {len(consistent_fields)}")
    print(f"Fields with INCONSISTENT types: {len(inconsistent_fields)}")

    print("\n--- INCONSISTENT FIELDS ---")
    for field, state_dtypes in inconsistent_fields:
        dtype_groups = defaultdict(list)
        for state, dtype in state_dtypes.items():
            dtype_groups[dtype].append(state)

        print(f"\n{field}:")
        for dtype, states in sorted(dtype_groups.items(), key=lambda x: -len(x[1])):
            if len(states) <= 5:
                print(f"  {dtype}: {', '.join(sorted(states))}")
            else:
                print(f"  {dtype}: {len(states)} states")

    # Save type analysis
    type_analysis = {
        'consistent': [(f, t, c) for f, t, c in consistent_fields],
        'inconsistent': {f: d for f, d in inconsistent_fields}
    }
    with open(OUTPUT_PATH, 'w') as f:
        json.dump(type_analysis, f, indent=2)

    print(f"\n\nType analysis saved to {OUTPUT_PATH}")

if __name__ == '__main__':
    main()
