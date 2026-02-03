#!/usr/bin/env python3
"""
HPMS National Dataset ETL Pipeline
Combines 52 state feature classes into a single nationwide attributes table.

Usage:
    python3 06_run_etl.py [--test] [--states STATE1,STATE2,...]

Options:
    --test          Process only first 1000 records per state for testing
    --states        Comma-separated list of state codes to process (default: all)
"""

import sys
import os
import json
import argparse
import warnings
import gc
from datetime import datetime

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import pyogrio
import pyogrio.raw

# Use paths relative to the project root
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, 'code'))
from etl_config import (
    FIELD_NAME_MAPPING, TARGET_SCHEMA, NULL_VALUES,
    FLOAT_FIELDS, STATE_FIPS
)

warnings.filterwarnings('ignore')

# Configuration
GDB_PATH = os.path.join(PROJECT_ROOT, 'data', 'HPMS2023.gdb')
OUTPUT_DIR = os.path.join(PROJECT_ROOT, 'output')
OUTPUT_PARQUET = f'{OUTPUT_DIR}/hpms_national.parquet'
OUTPUT_SCHEMA = f'{OUTPUT_DIR}/hpms_national_schema.json'
BATCH_SIZE = 200000  # Process this many records at a time


def normalize_field_name(field_name: str) -> str:
    """Normalize a field name to canonical form."""
    if field_name in FIELD_NAME_MAPPING:
        return FIELD_NAME_MAPPING[field_name]
    return field_name.upper()


def normalize_value(value, target_type: str):
    """Normalize a single value based on target type."""
    if value is None:
        return None

    str_val = str(value).strip()

    if str_val in NULL_VALUES or str_val.lower() == 'nan':
        return None

    try:
        if target_type == 'int':
            if str_val.endswith('.0'):
                str_val = str_val[:-2]
            if not str_val:
                return None
            return int(float(str_val))
        elif target_type == 'float':
            if not str_val:
                return None
            return float(str_val)
        elif target_type == 'str':
            return str_val if str_val else None
        else:
            return str_val
    except (ValueError, TypeError):
        return None


def get_canonical_columns():
    """Get sorted list of all canonical column names."""
    cols = set(TARGET_SCHEMA.keys())
    cols.add('STATE_CODE')
    return ['STATE_CODE'] + sorted(cols - {'STATE_CODE'})


def get_arrow_schema():
    """Create Arrow schema for output."""
    fields = [('STATE_CODE', pa.string())]

    for col in sorted(TARGET_SCHEMA.keys()):
        target_type = TARGET_SCHEMA[col]
        if target_type == 'int':
            fields.append((col, pa.int64()))
        elif target_type == 'float':
            fields.append((col, pa.float64()))
        else:
            fields.append((col, pa.string()))

    return pa.schema(fields)


def process_batch(field_data, meta, field_map, state_code, start_idx, end_idx, canonical_cols):
    """Process a batch of records and return as dict of arrays."""
    batch_size = end_idx - start_idx

    # Initialize column data
    col_data = {col: [None] * batch_size for col in canonical_cols}
    col_data['STATE_CODE'] = [state_code] * batch_size

    # Process each source field
    for j, src_field in enumerate(meta['fields']):
        tgt_field = field_map.get(src_field, src_field.upper())

        if tgt_field not in col_data:
            continue

        target_type = TARGET_SCHEMA.get(tgt_field, 'str')
        raw_data = field_data[j]

        col_data[tgt_field] = [
            normalize_value(raw_data[start_idx + i], target_type)
            for i in range(batch_size)
        ]

    return col_data


def dict_to_table(col_data: dict, schema: pa.Schema) -> pa.Table:
    """Convert column dict to PyArrow Table with given schema."""
    arrays = {}
    for field in schema:
        col = field.name
        values = col_data.get(col, [None] * len(col_data['STATE_CODE']))

        if field.type == pa.int64():
            arrays[col] = pa.array(values, type=pa.int64())
        elif field.type == pa.float64():
            arrays[col] = pa.array(values, type=pa.float64())
        else:
            arrays[col] = pa.array(values, type=pa.string())

    return pa.table(arrays, schema=schema)


def run_etl(test_mode: bool = False, states: list = None):
    """Run the full ETL pipeline with batched processing."""

    start_time = datetime.now()
    print("=" * 60)
    print("HPMS National Dataset ETL Pipeline")
    print(f"Started: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Test mode: {test_mode}")
    print(f"Batch size: {BATCH_SIZE:,}")
    print("=" * 60)

    # Get list of layers
    layers = pyogrio.list_layers(GDB_PATH)
    state_layers = [(name.split('_')[2], name) for name, _ in layers]

    if states:
        state_layers = [(s, l) for s, l in state_layers if s in states]

    print(f"\nProcessing {len(state_layers)} states...")

    stats = {
        'states_processed': 0,
        'total_source_records': 0,
        'total_output_records': 0,
        'records_per_state': {}
    }

    max_features = 1000 if test_mode else None
    canonical_cols = get_canonical_columns()
    arrow_schema = get_arrow_schema()

    # Use ParquetWriter for incremental writing
    writer = pq.ParquetWriter(OUTPUT_PARQUET, arrow_schema)

    for i, (state_code, layer_name) in enumerate(state_layers):
        print(f"  [{i+1:2d}/{len(state_layers)}] {state_code}...", end=" ", flush=True)

        try:
            # Get layer info
            info = pyogrio.read_info(GDB_PATH, layer=layer_name)
            total_features = info['features']
            source_fields = list(info['fields'])

            # Build field mapping
            field_map = {sf: normalize_field_name(sf) for sf in source_fields}

            # Determine how many records to process
            records_to_process = min(max_features, total_features) if max_features else total_features

            # Process in batches
            state_records = 0

            for batch_start in range(0, records_to_process, BATCH_SIZE):
                batch_end = min(batch_start + BATCH_SIZE, records_to_process)
                batch_count = batch_end - batch_start

                # Read batch
                meta, geometry, fids, field_data = pyogrio.raw.read(
                    GDB_PATH,
                    layer=layer_name,
                    read_geometry=False,
                    skip_features=batch_start,
                    max_features=batch_count
                )

                n_records = len(field_data[0]) if field_data else 0

                if n_records == 0:
                    break

                # Process batch
                col_data = {col: [None] * n_records for col in canonical_cols}
                col_data['STATE_CODE'] = [state_code] * n_records

                for j, src_field in enumerate(meta['fields']):
                    tgt_field = field_map.get(src_field, src_field.upper())
                    if tgt_field not in col_data:
                        continue

                    target_type = TARGET_SCHEMA.get(tgt_field, 'str')
                    raw_data = field_data[j]

                    col_data[tgt_field] = [
                        normalize_value(raw_data[k], target_type)
                        for k in range(n_records)
                    ]

                # Write batch to Parquet
                table = dict_to_table(col_data, arrow_schema)
                writer.write_table(table)

                state_records += n_records

                # Free memory
                del col_data
                del field_data
                del table
                gc.collect()

            stats['states_processed'] += 1
            stats['total_source_records'] += total_features
            stats['total_output_records'] += state_records
            stats['records_per_state'][state_code] = state_records

            print(f"{state_records:,} records")

        except Exception as e:
            print(f"ERROR: {e}")
            import traceback
            traceback.print_exc()
            continue

    # Close writer
    writer.close()

    file_size = os.path.getsize(OUTPUT_PARQUET) / (1024 * 1024)
    print(f"\n  Output: {OUTPUT_PARQUET}")
    print(f"  Size: {file_size:.1f} MB")

    # Write schema documentation
    schema_doc = {
        'generated': datetime.now().isoformat(),
        'test_mode': test_mode,
        'source': GDB_PATH,
        'output': OUTPUT_PARQUET,
        'stats': stats,
        'columns': [f.name for f in arrow_schema],
        'field_descriptions': {
            'STATE_CODE': '2-letter state abbreviation',
            'STATE_ID': 'FIPS state code',
            'ROUTE_ID': 'State-assigned route identifier',
            'BEGIN_POINT': 'Start milepoint of segment',
            'END_POINT': 'End milepoint of segment',
            'DATA_YEAR': 'Year of data collection',
            'F_SYSTEM': 'Functional system (1-7)',
            'NHS': 'National Highway System designation',
            'AADT': 'Annual Average Daily Traffic',
            'IRI': 'International Roughness Index',
            'PSR': 'Present Serviceability Rating',
        }
    }

    with open(OUTPUT_SCHEMA, 'w') as f:
        json.dump(schema_doc, f, indent=2)

    print(f"  Schema: {OUTPUT_SCHEMA}")

    # Summary
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()

    print(f"\n" + "=" * 60)
    print("ETL COMPLETE")
    print("=" * 60)
    print(f"  States processed: {stats['states_processed']}")
    print(f"  Source records: {stats['total_source_records']:,}")
    print(f"  Output records: {stats['total_output_records']:,}")
    print(f"  Duration: {duration:.1f} seconds ({duration/60:.1f} minutes)")
    print(f"  Output file: {OUTPUT_PARQUET}")

    return stats


def main():
    parser = argparse.ArgumentParser(description='HPMS National Dataset ETL')
    parser.add_argument('--test', action='store_true',
                        help='Test mode: process only 1000 records per state')
    parser.add_argument('--states', type=str, default=None,
                        help='Comma-separated list of state codes to process')

    args = parser.parse_args()

    states = None
    if args.states:
        states = [s.strip().upper() for s in args.states.split(',')]

    run_etl(test_mode=args.test, states=states)


if __name__ == '__main__':
    main()
