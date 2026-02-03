# HPMS National Dataset ETL Specification

**Status:** Complete
**Last Updated:** 2026-02-01 00:40

## Overview

This document specifies the ETL (Extract, Transform, Load) process for combining 52 state-level HPMS feature classes into a single nationwide attributes table.

## Source Data

- **Location:** `/workspace/data/HPMS2023.gdb/`
- **Format:** ESRI File Geodatabase
- **Feature Classes:** 52 (one per state/territory)
- **Total Records:** ~17.4 million
- **Geometry Type:** MultiLineString (EPSG:4326)

## Target Output

- **Format:** Parquet (columnar, compressed, efficient for large datasets)
- **Location:** `/workspace/output/hpms_national.parquet`
- **Schema:** Unified schema with normalized field names and types

---

## ETL Steps

### Step 1: Field Name Normalization

**Purpose:** Standardize field names across all states

**Transformations:**
- Convert all field names to UPPERCASE
- Map Michigan's mixed-case field names to standard names
- Correct typos and variants

**Field Name Mappings (key examples):**

| Source Field | Target Field | Affected States |
|--------------|--------------|-----------------|
| `RouteID` | `ROUTE_ID` | 51 states |
| `RouteId` | `ROUTE_ID` | MI |
| `Route_ID` | `ROUTE_ID` | MO |
| `StateID` / `StateId` | `STATE_ID` | All |
| `DataYear` | `DATA_YEAR` | All |
| `BeginPoint` | `BEGIN_POINT` | All |
| `EndPoint` | `END_POINT` | All |
| `F_System` | `F_SYSTEM` | MI |
| `SOUTE_NUMBER` | `ROUTE_NUMBER` | NJ (typo fix) |
| `SHOUDER_WIDTH_L` | `SHOULDER_WIDTH_L` | 51 states (typo fix) |
| `WIDENING_OBSTICLES` | `WIDENING_OBSTACLES` | All (typo fix) |
| `COUNTY_ID_1` | `COUNTY_ID_ALT` | VT (extra field) |
| `PCT_DH_Single` | `PCT_DH_SINGLE_UNIT` | MI |

**Total mappings defined:** 95+ field name normalizations

See `/workspace/code/etl_config.py` for complete mapping.

---

### Step 2: Schema Unification

**Purpose:** Create a superset schema containing all fields from all states

**Target Schema:** 118 fields organized into categories:

| Category | Fields | Example Fields |
|----------|--------|----------------|
| Core Identifiers | 5 | DATA_YEAR, STATE_ID, ROUTE_ID, BEGIN_POINT, END_POINT |
| Classification | 6 | F_SYSTEM, FACILITY_TYPE, NHS, OWNERSHIP, URBAN_ID, COUNTY_ID |
| Traffic | 10 | AADT, AADT_DATE, AADT_SINGLE_UNIT, K_FACTOR, DIR_FACTOR |
| Lanes | 7 | THROUGH_LANES, DIR_THROUGH_LANES, PEAK_LANES, LANE_WIDTH |
| Managed Lanes | 3 | MANAGED_LANES, MANAGED_LANES_TYPE, TOLL_ID |
| Median/Shoulder | 5 | MEDIAN_TYPE, MEDIAN_WIDTH, SHOULDER_TYPE, SHOULDER_WIDTH_* |
| Signals/Signs | 5 | SIGNAL_TYPE, PCT_GREEN_TIME, NUMBER_SIGNALS, STOP_SIGNS |
| Access/Speed | 3 | ACCESS_CONTROL, SPEED_LIMIT, IS_RESTRICTED |
| Pavement Condition | 16 | IRI, PSR, RUTTING, FAULTING, CRACKING_PERCENT + MI variants |
| Pavement Structure | 9 | YEAR_LAST_*, THICKNESS_*, BASE_TYPE, SOIL_TYPE |
| Geometry | 18 | CURVES_*, GRADES_*, TERRAIN_TYPE, PCT_PASS_SIGHT |
| Route Info | 4 | ROUTE_SIGNING, ROUTE_NUMBER, ROUTE_QUALIFIER, ROUTE_NAME |
| Other | 15 | TRAVEL_TIME_CODE, STRUCTURE_TYPE, IS_SAMPLE, etc. |
| Generic | 9 | Field6-Field81 (from incomplete states) |

See `/workspace/code/etl_config.py` for complete schema definition with types.

---

### Step 3: Data Type Standardization

**Purpose:** Ensure consistent data types across all records

**Type Conversion Strategy:**

| Target Type | Conversion Rule | Example Fields |
|-------------|-----------------|----------------|
| `int` | Parse as integer, NULL for invalid | F_SYSTEM, NHS, AADT, THROUGH_LANES |
| `float` | Parse as float, NULL for invalid | IRI, PSR, K_FACTOR, BEGIN_POINT |
| `str` | Keep as string, strip whitespace | ROUTE_ID, TOLL_ID, ROUTE_NUMBER |
| `datetime` | Parse date string (kept as str for now) | AADT_DATE, IRI_DATE |

**Handling Source Type Variations:**
- `object` (string) → Parse based on target type
- `int32/int16` → Cast to standard int
- `float64` → Keep as float
- `datetime64` → Convert to ISO string

**NULL Handling:**
- String values `'NULL'`, `'null'`, `''`, `'None'`, `'NA'`, `'N/A'` → Python `None`
- These will be stored as NULL in Parquet format

---

### Step 4: Value Normalization

**Purpose:** Clean and standardize field values

**Transformations:**

1. **NULL Value Conversion**
   - Convert string representations to actual NULL: `'NULL'`, `'null'`, `''`, `'None'`, `'NA'`, `'N/A'`

2. **Integer Value Cleanup**
   - Strip `.0` suffix from values like `'1.0'` → `1` for integer fields
   - Only for fields with integer target type (not floats like IRI, PSR)

3. **Whitespace Handling**
   - Strip leading/trailing whitespace from all string values

4. **State Code Addition**
   - Add `STATE_CODE` field with 2-letter state abbreviation
   - Derived from layer name (e.g., `HPMS_FULL_TX_2023` → `TX`)

---

### Step 5: Data Extraction and Combination

**Purpose:** Read all states and combine into single dataset

**Process:**
1. Iterate through all 52 feature classes
2. For each state:
   - Read data using `pyogrio.raw.read()` (no geometry)
   - Apply field name normalization via `FIELD_NAME_MAPPING`
   - Apply value normalization (NULL handling, type conversion)
   - Add `STATE_CODE` field with 2-letter abbreviation
3. Combine all records into single pandas DataFrame
4. Ensure all target schema fields exist (add as NULL if missing)

**Implementation:** `/workspace/code/06_run_etl.py`

**Memory Management:**
- Data read without geometry to reduce memory footprint
- Batched processing: 200,000 records at a time
- Explicit garbage collection after each batch
- Test mode available (`--test`) for processing 1000 records/state

---

### Step 6: Output Generation

**Purpose:** Write combined dataset to output format

**Output Files:**
- `hpms_national.parquet` - Full dataset in Parquet format
- `hpms_national_schema.json` - Schema documentation with:
  - Generation timestamp
  - Source/output paths
  - Statistics (records per state, totals)
  - Column names and pandas dtypes
  - Field descriptions for key fields

**Parquet Format Benefits:**
- Columnar storage for efficient queries
- Built-in compression
- Schema preservation
- Wide tool support (pandas, Spark, DuckDB, etc.)

---

## Validation

**Validation Results:**
- [x] Record count matches: 17,449,932 records
- [x] All 52 states present in output
- [x] All 110 target schema columns present
- [x] Data types consistent (verified via Parquet schema)
- [x] NULL values properly converted
- [x] Field name normalization applied (Michigan fields mapped)

**Validation Script:** `/workspace/code/07_validate_output.py`

**Note on Duplicates:** Some apparent duplicates exist when checking (STATE_CODE, ROUTE_ID, BEGIN_POINT, END_POINT). This is expected in HPMS data where road segments may have multiple records for different data items or time periods.

---

---

## Final Output Summary

| Metric | Value |
|--------|-------|
| Total Records | 17,449,932 |
| States Processed | 52 |
| Output Columns | 110 |
| Output File Size | 603 MB |
| Processing Time | 35.5 minutes |

**Output Files:**
- `/workspace/output/hpms_national.parquet` - Combined national dataset
- `/workspace/output/hpms_national_schema.json` - Schema documentation

---

## Change Log

| Date | Change |
|------|--------|
| 2026-01-31 | Initial specification created |
| 2026-02-01 | ETL completed successfully |
