#!/usr/bin/env python3
"""
Generate comprehensive feasibility report from analysis data.
Outputs: hpms_feasibility_report.md
"""

import json
import os
from datetime import datetime

# Use paths relative to the project root
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHEMA_PATH = os.path.join(PROJECT_ROOT, 'output', 'schema_analysis.json')
FIELD_PATH = os.path.join(PROJECT_ROOT, 'output', 'field_analysis.json')
TYPE_PATH = os.path.join(PROJECT_ROOT, 'output', 'type_analysis.json')
CATEGORICAL_PATH = os.path.join(PROJECT_ROOT, 'output', 'categorical_analysis.json')
OUTPUT_PATH = os.path.join(PROJECT_ROOT, 'output', 'hpms_feasibility_report.md')

def main():
    # Load analysis data
    with open(SCHEMA_PATH, 'r') as f:
        schemas = json.load(f)

    with open(FIELD_PATH, 'r') as f:
        field_analysis = json.load(f)

    with open(TYPE_PATH, 'r') as f:
        type_analysis = json.load(f)

    with open(CATEGORICAL_PATH, 'r') as f:
        categorical_analysis = json.load(f)

    # Calculate totals
    total_features = sum(s['feature_count'] for s in schemas.values())
    states_by_field_count = {}
    for state, info in schemas.items():
        count = len(info['fields'])
        if count not in states_by_field_count:
            states_by_field_count[count] = []
        states_by_field_count[count].append(state)

    report = f"""# HPMS 2023 Geodatabase Feasibility Assessment Report

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Executive Summary

This report assesses the feasibility of combining attribute data from 52 HPMS feature classes (one per U.S. state/territory) into a single nationwide table. The analysis reveals **significant schema and data inconsistencies** that will require careful handling during data integration.

### Key Findings

| Metric | Value |
|--------|-------|
| Total Feature Classes | 52 |
| Total Records | {total_features:,} |
| Unique Field Names | {len(field_analysis['field_coverage'])} |
| Fields Common to ALL States | {len(field_analysis['common_fields'])} |
| Fields with Type Inconsistencies | {len(type_analysis['inconsistent'])} |

### Feasibility Assessment: FEASIBLE WITH SIGNIFICANT DATA CLEANING

Combining the data is feasible but requires:
1. Field name normalization (especially for Michigan)
2. Data type standardization
3. NULL value handling
4. Categorical value normalization (removing .0 suffixes from floats)

---

## 1. Schema Consistency Analysis

### 1.1 Field Count Distribution

| Field Count | States |
|-------------|--------|
"""

    for count in sorted(states_by_field_count.keys()):
        states = states_by_field_count[count]
        report += f"| {count} | {', '.join(sorted(states))} ({len(states)} states) |\n"

    report += f"""
**Key Issue:** Michigan (MI) has 96 fields due to using different naming conventions (mixed case vs. UPPERCASE).

### 1.2 Common Fields (Present in ALL 52 States)

Only **{len(field_analysis['common_fields'])} fields** are present across all states:

| Field Name | Description |
|------------|-------------|
| DataYear | Year of data collection |
| BeginPoint | Start milepoint of segment |
| EndPoint | End milepoint of segment |
| AADT | Annual Average Daily Traffic |
| IRI | International Roughness Index |
| NHS | National Highway System designation |
| PSR | Present Serviceability Rating |
| Shape_Length | Geometry length |

### 1.3 Partial Fields (Present in Most States)

"""

    partial = field_analysis['partial_fields']
    high_coverage = [(f, c, s) for f, c, s in partial if c >= 40]
    report += f"**{len(high_coverage)} fields** are present in 40+ states:\n\n"
    report += "| Field | States | Missing In |\n"
    report += "|-------|--------|------------|\n"
    for field, count, states in sorted(high_coverage, key=lambda x: -x[1])[:20]:
        missing = set(schemas.keys()) - set(states)
        report += f"| {field} | {count}/52 | {', '.join(sorted(missing))} |\n"

    report += f"""
### 1.4 Michigan Naming Convention Issue

Michigan uses **mixed case** field names while all other states use UPPERCASE. Examples:

| Other States | Michigan |
|--------------|----------|
| AADT_COMBINATION | AADT_Combination |
| F_SYSTEM | F_System |
| SURFACE_TYPE | Surface_Type |
| THROUGH_LANES | Through_Lanes |

This affects ~76 fields and requires a case-insensitive mapping during data integration.

### 1.5 Other Anomalies

| State | Anomaly |
|-------|---------|
| NJ | Has field `SOUTE_NUMBER` (typo for ROUTE_NUMBER) |
| VT | Has field `COUNTY_ID_1` (extra field) |
| MO | Has field `Route_ID` (mixed case variant) |
| CT, HI, KS, ME, NH, NM, RI | Missing multiple standard fields |

---

## 2. Data Type Consistency Analysis

### 2.1 Summary

| Category | Count |
|----------|-------|
| Fields with consistent types | {len(type_analysis['consistent'])} |
| Fields with inconsistent types | {len(type_analysis['inconsistent'])} |

### 2.2 Type Inconsistencies

The following fields have different data types across states:

| Field | Primary Type | Exceptions |
|-------|--------------|------------|
"""

    for field, state_types in sorted(type_analysis['inconsistent'].items()):
        type_counts = {}
        for state, dtype in state_types.items():
            if dtype not in type_counts:
                type_counts[dtype] = []
            type_counts[dtype].append(state)

        sorted_types = sorted(type_counts.items(), key=lambda x: -len(x[1]))
        primary = sorted_types[0]
        exceptions = sorted_types[1:]

        exc_str = "; ".join([f"{t}: {', '.join(s)}" for t, s in exceptions])
        report += f"| {field} | {primary[0]} ({len(primary[1])} states) | {exc_str} |\n"

    report += """
### 2.3 Impact Assessment

Most fields are stored as `object` (string) type, even when they contain numeric values. This means:
- Numeric comparisons may fail without type conversion
- Storage efficiency is reduced
- Some states have properly typed fields (e.g., PA has AADT as int32, AADT_DATE as datetime64)

**Recommendation:** Cast all fields to appropriate types during data integration:
- Numeric codes (F_SYSTEM, NHS, etc.) -> int or nullable int
- Measurements (IRI, AADT, etc.) -> float or nullable float
- Dates -> datetime
- Route IDs -> string

---

## 3. Categorical Value Analysis

Values were sampled from 10 states (VT, TX, CA, FL, NY, OH, WY, DC, MI, PA).

### 3.1 Key Finding: Mixed Integer/Float Representations

Many categorical fields have values stored as both integers AND floats:

| Field | Example Values |
|-------|----------------|
| F_SYSTEM | '1', '1.0', '2', '2.0', ... |
| NHS | '1', '1.0', '2', '3', ... |
| SURFACE_TYPE | '1', '1.0', '2', '2.0', ... |

This inconsistency requires normalization (stripping '.0' suffixes).

### 3.2 NULL Value Representation

NULL values are stored as the string 'NULL' rather than actual database NULL values. This affects all categorical fields and requires conversion during import.

### 3.3 Categorical Field Value Ranges

"""

    for field, data in sorted(categorical_analysis.items()):
        values = data.get('unique_values', [])
        clean_values = sorted(set(v.replace('.0', '') for v in values if v != 'NULL'))
        report += f"**{field}** ({len(clean_values)} unique values):\n"
        if len(clean_values) <= 15:
            report += f"  `{', '.join(clean_values)}`\n\n"
        else:
            report += f"  `{', '.join(clean_values[:10])}` ... (+{len(clean_values)-10} more)\n\n"

    report += """---

## 4. Recommendations for Data Integration

### 4.1 Required Pre-Processing Steps

1. **Field Name Normalization**
   - Convert all field names to UPPERCASE
   - Handle Michigan's mixed-case naming
   - Map typos (SOUTE_NUMBER -> ROUTE_NUMBER)

2. **Data Type Standardization**
   - Define target schema with explicit types
   - Cast all fields consistently
   - Handle NULL string -> actual NULL conversion

3. **Value Normalization**
   - Strip '.0' suffixes from integer values stored as floats
   - Standardize NULL representation

4. **Schema Unification**
   - Create a superset schema containing all fields
   - Fields missing from certain states will be NULL

### 4.2 Proposed Target Schema

```sql
CREATE TABLE hpms_national (
    -- Core identifiers
    state_id INTEGER NOT NULL,      -- FIPS state code
    route_id VARCHAR(50),
    begin_point DECIMAL(10,3),
    end_point DECIMAL(10,3),
    data_year INTEGER,

    -- Classification
    f_system INTEGER,               -- 1-7
    facility_type INTEGER,          -- 1,2,4,5,6
    nhs INTEGER,                    -- 1-9
    ownership INTEGER,              -- FIPS county codes
    urban_id INTEGER,               -- Urban area codes

    -- Traffic
    aadt INTEGER,
    aadt_date DATE,
    aadt_single_unit INTEGER,
    aadt_combination INTEGER,

    -- Pavement
    iri DECIMAL(6,2),
    psr DECIMAL(4,2),
    surface_type INTEGER,

    -- ... (additional fields)

    -- Geometry (if needed)
    geometry GEOMETRY(MULTILINESTRING, 4326)
);
```

### 4.3 Estimated Effort

| Task | Complexity |
|------|------------|
| Schema mapping/normalization | Medium |
| ETL script development | Medium-High |
| Data validation rules | Medium |
| Testing across all states | High |

---

## 5. Appendices

### A. Total Records by State

| State | Records |
|-------|---------|
"""

    for state, info in sorted(schemas.items(), key=lambda x: -x[1]['feature_count']):
        report += f"| {state} | {info['feature_count']:,} |\n"

    report += f"""
**Total: {total_features:,} records**

### B. Files Generated

- `output/schema_analysis.json` - Raw schema data for all states
- `output/field_analysis.json` - Field coverage analysis
- `output/type_analysis.json` - Data type consistency analysis
- `output/categorical_analysis.json` - Categorical value analysis

---

*Report generated by Claude Code*
"""

    # Write report
    with open(OUTPUT_PATH, 'w') as f:
        f.write(report)

    print(f"Report generated: {OUTPUT_PATH}")
    print(f"Report size: {len(report):,} characters")

if __name__ == '__main__':
    main()
