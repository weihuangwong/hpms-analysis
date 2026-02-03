#!/usr/bin/env python3
"""
Validate the HPMS National Dataset output.
Performs various checks to ensure data quality.
"""

import json
import os
import sys

# Use paths relative to the project root
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, 'code'))

import pyarrow.parquet as pq
import pandas as pd
from etl_config import TARGET_SCHEMA, STATE_FIPS

OUTPUT_PARQUET = os.path.join(PROJECT_ROOT, 'output', 'hpms_national.parquet')
OUTPUT_SCHEMA = os.path.join(PROJECT_ROOT, 'output', 'hpms_national_schema.json')
EXPECTED_TOTAL = 17449932  # From feasibility report


def validate():
    print("=" * 60)
    print("HPMS National Dataset Validation")
    print("=" * 60)

    # Load schema documentation
    with open(OUTPUT_SCHEMA, 'r') as f:
        schema_doc = json.load(f)

    stats = schema_doc.get('stats', {})
    print(f"\n=== ETL Statistics ===")
    print(f"  States processed: {stats.get('states_processed', 'N/A')}")
    print(f"  Source records: {stats.get('total_source_records', 0):,}")
    print(f"  Output records: {stats.get('total_output_records', 0):,}")

    # Read Parquet metadata
    print(f"\n=== Parquet File Info ===")
    parquet_file = pq.ParquetFile(OUTPUT_PARQUET)
    metadata = parquet_file.metadata

    print(f"  Num rows: {metadata.num_rows:,}")
    print(f"  Num columns: {metadata.num_columns}")
    print(f"  Num row groups: {metadata.num_row_groups}")

    # Check record count
    print(f"\n=== Record Count Check ===")
    expected = stats.get('total_source_records', EXPECTED_TOTAL)
    actual = metadata.num_rows
    if actual == expected:
        print(f"  PASS: Record count matches ({actual:,})")
    else:
        print(f"  WARN: Expected {expected:,}, got {actual:,}")
        print(f"        Difference: {actual - expected:,}")

    # Check states
    print(f"\n=== State Coverage Check ===")
    records_per_state = stats.get('records_per_state', {})
    print(f"  States in output: {len(records_per_state)}")

    expected_states = set(STATE_FIPS.keys())
    actual_states = set(records_per_state.keys())

    missing = expected_states - actual_states
    extra = actual_states - expected_states

    if not missing:
        print(f"  PASS: All {len(expected_states)} expected states present")
    else:
        print(f"  FAIL: Missing states: {missing}")

    if extra:
        print(f"  NOTE: Extra states: {extra}")

    # Check columns
    print(f"\n=== Column Check ===")
    schema = parquet_file.schema_arrow
    columns = [f.name for f in schema]

    print(f"  Total columns: {len(columns)}")
    print(f"  Expected columns (from TARGET_SCHEMA): {len(TARGET_SCHEMA) + 1}")  # +1 for STATE_CODE

    # Sample data validation
    print(f"\n=== Sample Data Validation ===")

    # Read a small sample
    df = pd.read_parquet(OUTPUT_PARQUET, columns=[
        'STATE_CODE', 'STATE_ID', 'ROUTE_ID', 'F_SYSTEM', 'NHS', 'AADT', 'IRI'
    ])

    # Check for string 'NULL' values (should be converted to None)
    for col in df.columns:
        if df[col].dtype == 'object':
            null_strings = (df[col] == 'NULL').sum()
            if null_strings > 0:
                print(f"  WARN: Column {col} has {null_strings} string 'NULL' values")

    # Check state distribution
    state_counts = df['STATE_CODE'].value_counts()
    print(f"\n  State distribution (top 5):")
    for state, count in state_counts.head(5).items():
        print(f"    {state}: {count:,}")

    print(f"\n  State distribution (bottom 5):")
    for state, count in state_counts.tail(5).items():
        print(f"    {state}: {count:,}")

    # Check for duplicates (sample)
    print(f"\n=== Duplicate Check (sample) ===")
    sample = df.head(100000)
    key_cols = ['STATE_CODE', 'ROUTE_ID', 'BEGIN_POINT', 'END_POINT']
    available_key_cols = [c for c in key_cols if c in sample.columns]
    dupes = sample.duplicated(subset=available_key_cols).sum()
    print(f"  Duplicates in first 100K rows: {dupes}")

    # Data type summary
    print(f"\n=== Data Type Summary ===")
    for field in schema:
        print(f"  {field.name}: {field.type}")
        if len([f for f in schema]) > 20:
            break
    print(f"  ... and {len(schema) - 20} more columns")

    print(f"\n" + "=" * 60)
    print("Validation Complete")
    print("=" * 60)


if __name__ == '__main__':
    validate()
