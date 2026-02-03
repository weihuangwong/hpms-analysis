#!/usr/bin/env python3
"""
Analyze categorical field values across sample states.
Samples data from 10 states to examine value consistency.
Outputs: categorical_analysis.json
"""

import pyogrio
import pyogrio.raw
import warnings
import json
import os
from collections import defaultdict

warnings.filterwarnings('ignore')

# Use paths relative to the project root
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GDB_PATH = os.path.join(PROJECT_ROOT, 'data', 'HPMS2023.gdb')
OUTPUT_PATH = os.path.join(PROJECT_ROOT, 'output', 'categorical_analysis.json')

# Key categorical fields to analyze
CATEGORICAL_FIELDS = [
    'F_SYSTEM', 'FACILITY_TYPE', 'OWNERSHIP', 'NHS', 'URBAN_ID',
    'ACCESS_CONTROL', 'SURFACE_TYPE', 'MEDIAN_TYPE', 'TERRAIN_TYPE',
    'ROUTE_SIGNING', 'SIGNAL_TYPE', 'STRUCTURE_TYPE', 'BASE_TYPE',
    'SOIL_TYPE', 'MANAGED_LANES', 'IS_RESTRICTED', 'IS_SAMPLE'
]

# Sample a subset of states
SAMPLE_STATES = ['VT', 'TX', 'CA', 'FL', 'NY', 'OH', 'WY', 'DC', 'MI', 'PA']

def main():
    print("=== CATEGORICAL VALUE ANALYSIS ===\n")
    print(f"Sampling {len(SAMPLE_STATES)} states: {', '.join(SAMPLE_STATES)}\n")

    # Collect unique values per field per state
    field_values = defaultdict(lambda: defaultdict(set))

    for state in SAMPLE_STATES:
        layer_name = f'HPMS_FULL_{state}_2023'
        print(f"Reading {state}...", end=" ", flush=True)

        try:
            info = pyogrio.read_info(GDB_PATH, layer=layer_name)
            available_fields = list(info['fields'])

            # Find which categorical fields are available
            fields_to_read = []
            field_mapping = {}
            for cf in CATEGORICAL_FIELDS:
                if cf in available_fields:
                    fields_to_read.append(cf)
                    field_mapping[cf] = cf
                else:
                    # Try case-insensitive match
                    for af in available_fields:
                        if af.upper().replace('_', '') == cf.upper().replace('_', ''):
                            fields_to_read.append(af)
                            field_mapping[af] = cf
                            break

            if fields_to_read:
                # raw.read returns (meta, geometry, fids, field_data)
                meta, geometry, fids, field_data = pyogrio.raw.read(
                    GDB_PATH,
                    layer=layer_name,
                    columns=fields_to_read,
                    read_geometry=False,
                    max_features=50000
                )

                for i, col_name in enumerate(meta['fields']):
                    canonical = field_mapping.get(col_name, col_name)
                    col_data = field_data[i]
                    # Get unique non-null values
                    unique_vals = set()
                    for v in col_data:
                        if v is not None:
                            sv = str(v).strip()
                            if sv and sv != 'nan' and sv != 'None':
                                unique_vals.add(sv)
                    field_values[canonical][state] = unique_vals

                n_rows = len(field_data[0]) if field_data else 0
                print(f"{n_rows} rows, {len(fields_to_read)} fields")
            else:
                print("no categorical fields found")

        except Exception as e:
            print(f"ERROR: {e}")

    # Analyze consistency
    print("\n" + "="*60)
    print("CATEGORICAL VALUE COMPARISON")
    print("="*60)

    results = {}
    for field in CATEGORICAL_FIELDS:
        if field in field_values and field_values[field]:
            all_values = set()
            state_values = field_values[field]
            for state, values in state_values.items():
                all_values.update(values)

            states_with_field = list(state_values.keys())
            if len(states_with_field) >= 1:
                results[field] = {
                    'states_sampled': len(states_with_field),
                    'unique_values': sorted(all_values),
                    'value_count': len(all_values)
                }

                print(f"\n{field}:")
                print(f"  States with field: {len(states_with_field)}")
                print(f"  Unique values: {sorted(all_values)}")

    # Save results
    with open(OUTPUT_PATH, 'w') as f:
        json.dump(results, f, indent=2, default=list)

    print(f"\n\nCategorical analysis saved to {OUTPUT_PATH}")

if __name__ == '__main__':
    main()
