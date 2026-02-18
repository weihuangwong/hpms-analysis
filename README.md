# HPMS 2023 National Dataset ETL Pipeline

Tools for analyzing and processing the Highway Performance Monitoring System (HPMS) 2023 geodatabase, combining 52 state-level feature classes into a single nationwide Parquet dataset.

## Overview

The HPMS is an annual dataset published by FHWA containing road network attributes for all 50 US states, DC, and Puerto Rico. This project provides:

1. **Feasibility Assessment Scripts** - Analyze schema differences across states
2. **ETL Pipeline** - Combine all states into a unified national dataset
3. **Web Visualization App** - View road segments on an interactive map

## Data Requirements

You'll need the HPMS 2023 geodatabase:

1. Download `HPMS2023.gdb.zip` from the BTS website (https://geodata.bts.gov/datasets/483bd180fe814872b82a66dbf65e25f0/about)
2. Extract to `data/HPMS2023.gdb/`

The geodatabase is approximately 4.35 GB compressed and 12 GB uncompressed.

## Installation

### Prerequisites

- Python 3.8+
- pip

### Install Dependencies

Run the setup script:

```bash
./setup.sh
```

Or install manually:

```bash
pip install -r requirements.txt
```

## Usage

### Run the ETL Pipeline

```bash
# Full run - all 52 states (~35 minutes, produces 603 MB output)
python code/06_run_etl.py

# Test mode - 1000 records per state (quick verification)
python code/06_run_etl.py --test

# Specific states only
python code/06_run_etl.py --states TX,CA,NY

# Validate output
python code/07_validate_output.py
```

### Run Feasibility Assessment (Optional)

These scripts analyze schema differences across states:

```bash
python code/01_extract_schemas.py
python code/02_analyze_field_consistency.py
python code/03_analyze_type_consistency.py
python code/04_analyze_categorical_values.py
python code/05_generate_report.py
```

### Run Web Visualization App

```bash
cd app
python server.py
```

Then open http://localhost:8888 in your browser.

## Output

All outputs are written to `output/`:

| File | Description |
|------|-------------|
| `hpms_national.parquet` | Combined national dataset (603 MB, 17.4M records) |
| `hpms_national_schema.json` | Schema documentation |
| `schema_analysis.json` | Raw schema data for all states |
| `field_analysis.json` | Field coverage analysis |
| `type_analysis.json` | Data type consistency analysis |
| `categorical_analysis.json` | Categorical value analysis |
| `hpms_feasibility_report.md` | Feasibility assessment report |

## Project Structure

```
.
├── code/                    # ETL and analysis scripts
│   ├── 01_extract_schemas.py
│   ├── 02_analyze_field_consistency.py
│   ├── 03_analyze_type_consistency.py
│   ├── 04_analyze_categorical_values.py
│   ├── 05_generate_report.py
│   ├── 06_run_etl.py        # Main ETL pipeline
│   ├── 07_validate_output.py
│   └── etl_config.py        # Field mappings and schema
├── app/                     # Web visualization app
│   ├── server.py            # Flask backend
│   ├── index.html           # Frontend
│   └── run.py               # Startup script
├── data/                    # Data directory (not in repo)
│   └── HPMS2023.gdb/        # ESRI File Geodatabase
├── docs/                    # Documentation
├── output/                  # Generated outputs
├── logs/                    # Session logs
├── requirements.txt         # Python dependencies
├── setup.sh                 # Installation script
└── README.md
```

## Key Technical Details

### Schema Normalization

The ETL pipeline handles several data quality issues:

- **Mixed-case field names** - Michigan uses `F_System` instead of `F_SYSTEM`
- **Typos** - `SOUTE_NUMBER` (NJ), `SHOUDER_WIDTH_L`, `WIDENING_OBSTICLES`
- **Generic field names** - Some states use `Field6` for `F_SYSTEM`
- **NULL handling** - Converts string 'NULL' to actual null values
- **Type coercion** - Normalizes integers stored as floats (e.g., `1.0` → `1`)

### Output Schema

The national dataset contains 110 columns including:

- **Identifiers**: STATE_CODE, STATE_ID, ROUTE_ID, BEGIN_POINT, END_POINT
- **Classification**: F_SYSTEM, FACILITY_TYPE, NHS, OWNERSHIP
- **Traffic**: AADT, AADT_SINGLE_UNIT, AADT_COMBINATION, K_FACTOR
- **Pavement**: IRI, PSR, RUTTING, FAULTING, CRACKING_PERCENT
- **Geometry**: SHAPE_LENGTH

See `code/etl_config.py` for the complete schema definition.

## Documentation

- `docs/hpms2023_metadata.html` - Geodatabase metadata
- `docs/hpms_field_manual_dec2016.pdf` - HPMS Field Manual

## License

This project processes public HPMS data from FHWA. The code is provided as-is for educational and research purposes.
