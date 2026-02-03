#!/usr/bin/env python3
"""
Extract schema information from all 52 HPMS feature classes.
Outputs: schema_analysis.json
"""

import pyogrio
import warnings
import json

warnings.filterwarnings('ignore')

import os

# Use paths relative to the project root
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GDB_PATH = os.path.join(PROJECT_ROOT, 'data', 'HPMS2023.gdb')
OUTPUT_PATH = os.path.join(PROJECT_ROOT, 'output', 'schema_analysis.json')

def main():
    # Get all layers
    layers = pyogrio.list_layers(GDB_PATH)
    print(f"Total layers: {len(layers)}")

    # Extract schema info for each layer
    schemas = {}
    for layer_name, geom_type in layers:
        info = pyogrio.read_info(GDB_PATH, layer=layer_name)
        state_code = layer_name.split('_')[2]  # Extract state code from HPMS_FULL_XX_2023

        schemas[state_code] = {
            'layer_name': layer_name,
            'feature_count': info['features'],
            'crs': info['crs'],
            'fields': list(info['fields']),
            'dtypes': [str(d) for d in info['dtypes']]
        }
        print(f"  {state_code}: {info['features']:,} features, {len(info['fields'])} fields")

    # Save to JSON
    with open(OUTPUT_PATH, 'w') as f:
        json.dump(schemas, f, indent=2)

    print(f"\nSchema data saved to {OUTPUT_PATH}")

if __name__ == '__main__':
    main()
