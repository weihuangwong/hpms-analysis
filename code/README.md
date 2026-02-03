# HPMS Analysis and ETL Code

Scripts for analyzing the HPMS 2023 geodatabase and combining state-level feature classes into a single nationwide table.

## Prerequisites

Install dependencies from the project root:

```bash
./setup.sh
# or: pip install -r requirements.txt
```

## Scripts

### Phase 1: Feasibility Assessment

| Script | Description | Output |
|--------|-------------|--------|
| `01_extract_schemas.py` | Extract schema info from all 52 feature classes | `schema_analysis.json` |
| `02_analyze_field_consistency.py` | Identify common/partial/unique fields | `field_analysis.json` |
| `03_analyze_type_consistency.py` | Check data type consistency | `type_analysis.json` |
| `04_analyze_categorical_values.py` | Sample categorical values from 10 states | `categorical_analysis.json` |
| `05_generate_report.py` | Generate final markdown report | `hpms_feasibility_report.md` |

### Phase 2: ETL Pipeline

| Script | Description | Output |
|--------|-------------|--------|
| `etl_config.py` | Configuration: field mappings, schema, rules | (imported by ETL) |
| `06_run_etl.py` | Main ETL pipeline | `hpms_national.parquet` |
| `07_validate_output.py` | Validate ETL output | (console output) |

## Usage

Run all commands from the project root directory.

### Run Feasibility Assessment
```bash
python code/01_extract_schemas.py
python code/02_analyze_field_consistency.py
python code/03_analyze_type_consistency.py
python code/04_analyze_categorical_values.py
python code/05_generate_report.py
```

### Run ETL Pipeline
```bash
# Full run (all 52 states)
python code/06_run_etl.py

# Test mode (1000 records per state)
python code/06_run_etl.py --test

# Specific states only
python code/06_run_etl.py --states TX,CA,NY

# Validate output
python code/07_validate_output.py
```

## Output

All outputs are written to `output/`:

- **Analysis Files:** `*_analysis.json`, `hpms_feasibility_report.md`
- **ETL Output:** `hpms_national.parquet` (603 MB, 17.4M records)
- **ETL Docs:** `hpms_national_schema.json`, `etl_specs.md`
