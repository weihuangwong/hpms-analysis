# HPMS 2023 Geodatabase Feasibility Assessment Report

**Generated:** 2026-01-31 21:58:58

## Executive Summary

This report assesses the feasibility of combining attribute data from 52 HPMS feature classes (one per U.S. state/territory) into a single nationwide table. The analysis reveals **significant schema and data inconsistencies** that will require careful handling during data integration.

### Key Findings

| Metric                           | Value      |
| -------------------------------- | ---------- |
| Total Feature Classes            | 52         |
| Total Records                    | 17,449,932 |
| Unique Field Names               | 184        |
| Fields Common to ALL States      | 8          |
| Fields with Type Inconsistencies | 22         |

### Feasibility Assessment: ⚠️ FEASIBLE WITH SIGNIFICANT DATA CLEANING

Combining the data is feasible but requires:

1. Field name normalization (especially for Michigan)
2. Data type standardization
3. NULL value handling
4. Categorical value normalization (removing .0 suffixes from floats)

---

## 1. Schema Consistency Analysis

### 1.1 Field Count Distribution

| Field Count | States                                                                                                                                                                                                             |
| ----------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 84          | AK, AL, AR, AZ, CA, CO, CT, DC, DE, FL, GA, HI, IA, ID, IL, IN, KS, KY, LA, MA, MD, ME, MN, MS, MT, NC, ND, NE, NH, NJ, NM, NV, NY, OH, OK, OR, PA, PR, RI, SC, SD, TN, TX, UT, VA, VT, WA, WI, WV, WY (50 states) |
| 85          | MO (1 states)                                                                                                                                                                                                      |
| 96          | MI (1 states)                                                                                                                                                                                                      |

**Key Issue:** Michigan (MI) has 96 fields due to using different naming conventions (mixed case vs. UPPERCASE).

### 1.2 Common Fields (Present in ALL 52 States)

Only **8 fields** are present across all states:

| Field Name   | Description                         |
| ------------ | ----------------------------------- |
| DataYear     | Year of data collection             |
| BeginPoint   | Start milepoint of segment          |
| EndPoint     | End milepoint of segment            |
| AADT         | Annual Average Daily Traffic        |
| IRI          | International Roughness Index       |
| NHS          | National Highway System designation |
| PSR          | Present Serviceability Rating       |
| Shape_Length | Geometry length                     |

### 1.3 Partial Fields (Present in Most States)

**76 fields** are present in 40+ states:

| Field              | States | Missing In |
| ------------------ | ------ | ---------- |
| AADT_COMBINATION   | 51/52  | MI         |
| AADT_DATE          | 51/52  | MI         |
| AADT_SINGLE_UNIT   | 51/52  | MI         |
| ACCESS_CONTROL     | 51/52  | MI         |
| AT_GRADE_OTHER     | 51/52  | MI         |
| BASE_THICKNESS     | 51/52  | MI         |
| BASE_TYPE          | 51/52  | MI         |
| COUNTER_PEAK_LANES | 51/52  | MI         |
| CRACKING_PERCENT   | 51/52  | MI         |
| CURVES_A           | 51/52  | MI         |
| CURVES_B           | 51/52  | MI         |
| CURVES_C           | 51/52  | MI         |
| CURVES_D           | 51/52  | MI         |
| CURVES_E           | 51/52  | MI         |
| CURVES_F           | 51/52  | MI         |
| DIR_FACTOR         | 51/52  | MI         |
| DIR_THROUGH_LANES  | 51/52  | MI         |
| FAULTING           | 51/52  | MI         |
| FUTURE_AADT        | 51/52  | MI         |
| FUTURE_AADT_YEAR   | 51/52  | MI         |

### 1.4 Michigan Naming Convention Issue

Michigan uses **mixed case** field names while all other states use UPPERCASE. Examples:

| Other States     | Michigan         |
| ---------------- | ---------------- |
| AADT_COMBINATION | AADT_Combination |
| F_SYSTEM         | F_System         |
| SURFACE_TYPE     | Surface_Type     |
| THROUGH_LANES    | Through_Lanes    |

This affects ~76 fields and requires a case-insensitive mapping during data integration.

### 1.5 Other Anomalies

| State                      | Anomaly                                          |
| -------------------------- | ------------------------------------------------ |
| NJ                         | Has field `SOUTE_NUMBER` (typo for ROUTE_NUMBER) |
| VT                         | Has field `COUNTY_ID_1` (extra field)            |
| MO                         | Has field `Route_ID` (mixed case variant)        |
| CT, HI, KS, ME, NH, NM, RI | Missing multiple standard fields                 |

---

## 2. Data Type Consistency Analysis

### 2.1 Summary

| Category                       | Count |
| ------------------------------ | ----- |
| Fields with consistent types   | 162   |
| Fields with inconsistent types | 22    |

### 2.2 Type Inconsistencies

The following fields have different data types across states:

| Field                  | Primary Type       | Exceptions                                                                                |
| ---------------------- | ------------------ | ----------------------------------------------------------------------------------------- |
| AADT                   | object (50 states) | int32: PA, MI                                                                             |
| AADT_DATE              | object (50 states) | datetime64[ms]: PA                                                                        |
| ACCESS_CONTROL         | object (47 states) | int32: SD, MN, AL, IA                                                                     |
| COUNTY_ID              | object (32 states) | int32: WY, AK, DE, MD, GA, FL, SD, MN, UT, AL, OK, ID, MT, IA                             |
| DataYear               | int32 (51 states)  | int16: MI                                                                                 |
| FACILITY_TYPE          | object (25 states) | int32: WY, WI, AK, DE, MD, GA, FL, PA, SD, CO, AR, MN, UT, AL, MS, KY, OK, MT, IL         |
| F_SYSTEM               | object (23 states) | int32: WY, WI, AK, DE, MD, GA, FL, PA, SD, CO, AR, MN, UT, WA, AL, MS, KY, OK, MT, IL, NE |
| IRI                    | object (51 states) | int16: MI                                                                                 |
| LANE_WIDTH             | object (50 states) | int32: SD                                                                                 |
| MAINTENANCE_OPERATIONS | object (47 states) | int32: MS                                                                                 |
| MEDIAN_TYPE            | object (50 states) | int32: IA                                                                                 |
| NHS                    | object (51 states) | int16: MI                                                                                 |
| OWNERSHIP              | object (32 states) | int32: WY, WI, AK, DE, GA, SD, MN, UT, AL, MS, KY, MT                                     |
| PSR                    | object (51 states) | float64: MI                                                                               |
| ROUTE_NUMBER           | object (48 states) | float64: MN                                                                               |
| ROUTE_QUALIFIER        | object (46 states) | int32: SD, MN                                                                             |
| ROUTE_SIGNING          | object (47 states) | int32: SD, MN                                                                             |
| RouteID                | object (47 states) | int32: WI, NY, MO; float64: NC                                                            |
| SHOULDER_TYPE          | object (49 states) | int32: SD, IA                                                                             |
| SURFACE_TYPE           | object (50 states) | int32: SD                                                                                 |
| THROUGH_LANES          | object (49 states) | int32: GA, SD                                                                             |
| URBAN_ID               | object (24 states) | int32: WY, WI, AK, DE, MD, GA, PA, SD, CO, AR, MN, UT, OR, AL, MS, KY, OK, MT, IA, NE     |

### 2.3 Impact Assessment

Most fields are stored as `object` (string) type, even when they contain numeric values. This means:

- Numeric comparisons may fail without type conversion
- Storage efficiency is reduced
- Some states have properly typed fields (e.g., PA has AADT as int32, AADT_DATE as datetime64)

**Recommendation:** Cast all fields to appropriate types during data integration:

- Numeric codes (F_SYSTEM, NHS, etc.) → int or nullable int
- Measurements (IRI, AADT, etc.) → float or nullable float
- Dates → datetime
- Route IDs → string

---

## 3. Categorical Value Analysis

Values were sampled from 10 states (VT, TX, CA, FL, NY, OH, WY, DC, MI, PA).

### 3.1 Key Finding: Mixed Integer/Float Representations

Many categorical fields have values stored as both integers AND floats:

| Field        | Example Values              |
| ------------ | --------------------------- |
| F_SYSTEM     | '1', '1.0', '2', '2.0', ... |
| NHS          | '1', '1.0', '2', '3', ...   |
| SURFACE_TYPE | '1', '1.0', '2', '2.0', ... |

This inconsistency requires normalization (stripping '.0' suffixes).

### 3.2 NULL Value Representation

NULL values are stored as the string 'NULL' rather than actual database NULL values. This affects all categorical fields and requires conversion during import.

### 3.3 Categorical Field Value Ranges

**ACCESS_CONTROL** (3 unique values):
`1, 2, 3`

**BASE_TYPE** (7 unique values):
`1, 2, 3, 5, 6, 7, 8`

**FACILITY_TYPE** (5 unique values):
`1, 2, 4, 5, 6`

**F_SYSTEM** (7 unique values):
`1, 2, 3, 4, 5, 6, 7`

**IS_RESTRICTED** (1 unique values):
`1`

**IS_SAMPLE** (1 unique values):
`1`

**MANAGED_LANES** (5 unique values):
`1, 2, 3, 4, 5`

**MEDIAN_TYPE** (7 unique values):
`1, 2, 3, 4, 5, 6, 7`

**NHS** (9 unique values):
`1, 2, 3, 4, 5, 6, 7, 8, 9`

**OWNERSHIP** (270 unique values):
`1, 101, 103, 105, 107, 109, 11, 111, 113, 115` ... (+260 more)

**ROUTE_SIGNING** (9 unique values):
`1, 10, 2, 3, 4, 5, 6, 7, 8`

**SIGNAL_TYPE** (5 unique values):
`1, 2, 3, 4, 5`

**SOIL_TYPE** (0 unique values):
``

**STRUCTURE_TYPE** (3 unique values):
`1, 2, 3`

**SURFACE_TYPE** (11 unique values):
`1, 10, 11, 2, 3, 4, 5, 6, 7, 8, 9`

**TERRAIN_TYPE** (3 unique values):
`1, 2, 3`

**URBAN_ID** (200 unique values):
`10972, 11350, 11755, 12754, 13375, 13510, 14482, 1495, 15184, 16237` ... (+190 more)

---

## 4. Recommendations for Data Integration

### 4.1 Required Pre-Processing Steps

1. **Field Name Normalization**
   - Convert all field names to UPPERCASE
   - Handle Michigan's mixed-case naming
   - Map typos (SOUTE_NUMBER → ROUTE_NUMBER)

2. **Data Type Standardization**
   - Define target schema with explicit types
   - Cast all fields consistently
   - Handle NULL string → actual NULL conversion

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

| Task                         | Complexity  |
| ---------------------------- | ----------- |
| Schema mapping/normalization | Medium      |
| ETL script development       | Medium-High |
| Data validation rules        | Medium      |
| Testing across all states    | High        |

---

## 5. Appendices

### A. Total Records by State

| State | Records   |
| ----- | --------- |
| PA    | 1,001,408 |
| TX    | 971,792   |
| CA    | 957,139   |
| IL    | 934,998   |
| WI    | 871,237   |
| MI    | 689,921   |
| NY    | 679,351   |
| FL    | 601,565   |
| OR    | 579,208   |
| VA    | 560,028   |
| MO    | 553,840   |
| MN    | 522,293   |
| NE    | 516,419   |
| IN    | 510,051   |
| OH    | 495,834   |
| NC    | 475,091   |
| MA    | 452,333   |
| GA    | 415,722   |
| LA    | 398,232   |
| KY    | 347,679   |
| AL    | 345,959   |
| IA    | 343,613   |
| WA    | 289,381   |
| OK    | 278,826   |
| UT    | 263,298   |
| SC    | 239,463   |
| AR    | 230,342   |
| KS    | 221,359   |
| SD    | 186,469   |
| AZ    | 185,106   |
| MS    | 179,314   |
| CO    | 170,000   |
| NM    | 157,980   |
| ID    | 151,514   |
| MD    | 142,988   |
| ND    | 141,181   |
| NH    | 132,099   |
| MT    | 126,611   |
| NV    | 126,573   |
| TN    | 117,929   |
| WV    | 113,934   |
| ME    | 105,840   |
| HI    | 105,840   |
| CT    | 93,558    |
| WY    | 81,220    |
| DE    | 75,135    |
| NJ    | 73,522    |
| VT    | 67,065    |
| AK    | 56,493    |
| RI    | 54,509    |
| PR    | 45,687    |
| DC    | 12,983    |

**Total: 17,449,932 records**

### B. Files Generated

- `/workspace/output/schema_analysis.json` - Raw schema data for all states
- `/workspace/output/field_analysis.json` - Field coverage analysis
- `/workspace/output/type_analysis.json` - Data type consistency analysis
- `/workspace/output/categorical_analysis.json` - Categorical value analysis

---

_Report generated by Claude Code_
