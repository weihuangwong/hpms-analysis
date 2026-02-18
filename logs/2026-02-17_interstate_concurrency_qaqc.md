# Session Log: Interstate Concurrency / Overlap QA/QC

**Date:** 2026-02-17
**Objective:** For each state, identify RouteIDs that have any section with F_SYSTEM = 1 (Interstate), compute an overlap/concurrency ratio using linear referencing, and report per-state averages.

## Methodology

- Used the pre-built `output/hpms_national.parquet` (17.4M rows, canonical field names from ETL pipeline)
- Key columns: `STATE_ID`, `ROUTE_ID`, `BEGIN_POINT`, `END_POINT`, `F_SYSTEM`
- **Step 1:** Find all (STATE_ID, ROUTE_ID) pairs where at least one section has F_SYSTEM == 1.0
- **Step 2:** For each eligible route, sort sections by BEGIN_POINT and merge overlapping [BEGIN_POINT, END_POINT] intervals
- **Step 3:** Compute `ratio = merged_length / sum_of_individual_lengths`
  - ratio = 1.0: no overlap within a RouteID
  - ratio < 1.0: some sections share milepoint ranges (concurrent/divided reporting)
- **Step 4:** Average ratio across eligible routes per state

## Geometry vs. Linear Referencing

User asked whether geometry from the GDB was needed. **It is not**, because:
- The overlap is measured in the milepoint domain (BEGIN_POINT, END_POINT), which is self-consistent
- Both numerator and denominator are in the same unit (milepoints), so the ratio is valid
- Geometry would only be needed to detect spatial overlap *across different RouteIDs* sharing the same physical pavement, which was not the goal here

## Results

- **62,142** eligible (state, route) pairs across 45 states + DC + PR
- **915,281** rows processed
- **Mississippi** is the only state with mean ratio < 1.0 (mean = 0.9999, min = 0.8288)
  - Route `24_0110P1` has paired sections for both directions of a divided roadway, each covering identical milepoint ranges — a reporting convention difference
- All other states report ratio = 1.0000 exactly, indicating no overlapping milepoints within any RouteID

## Interpretation

The near-universal ratio of 1.0 suggests that states generally either:
1. Use distinct RouteIDs for each direction of a divided highway, OR
2. Assign non-overlapping milepoint ranges to sections even if physically coincident

Mississippi's lower ratio reflects a different convention: same RouteID for both directions, with each direction's sections covering the same BEGIN_POINT–END_POINT span.

## Files Created

- `code/08_interstate_concurrency_analysis.py` — Analysis script
- `output/interstate_concurrency.csv` — State-level summary (n_routes, mean/min/max ratio)
- `output/interstate_concurrency_by_route.csv` — Route-level detail

## Notes

- F_SYSTEM is stored as float64 in parquet; comparison uses `== 1.0`
- Sections with END_POINT <= BEGIN_POINT are excluded as invalid
- Rows with null ROUTE_ID, BEGIN_POINT, or END_POINT are dropped before analysis
- HI, KS, CT, RI, NH, ME, NM use generic field names in raw GDB, but ETL already normalized these to canonical names

---

## QA/QC: Long Section Anomalies

**Objective:** Flag RouteIDs (among interstate-eligible routes) with individual sections ≥ 50 miles.

### Findings

Missouri is a systematic outlier — 6 routes with sections of 106–293 miles, some with just 1–3 sections for an entire interstate. 8 states total have at least one section ≥ 50 miles.

| State | RouteID | Longest Section | N Sections |
|-------|---------|----------------|------------|
| MO | 10 | 293 mi | 1 |
| MO | 3506 | 248 mi | 3 |
| MO | 12 | 208 mi | 3 |
| MO | 1036008 | 138 mi | 5 |
| MO | 5865 | 129 mi | 1 |
| MO | 4984 | 106 mi | 3 |
| TX | IH0035-KG | 97 mi | 6,269 |
| TX | IH0069E-KG | 80 mi | 1,019 |
| KY | 059-I-0275-000 | 76 mi | 101 |
| KY | 059-I-0275-010 | 76 mi | 3 |
| CO | 025A_DEC | 76 mi | 19 |
| NJ | 00000287_S | 68 mi | 1 |
| CO | 076A_DEC | 59 mi | 8 |
| MS | 06_0069Z1 | 57 mi | 1 |
| MN | 0100...35-D | 50 mi | 26 |
| AL | NC0009590073 | 50 mi | 1 |

### Open Questions / Next Steps

- Are the MO routes valid (intentionally coarse reporting), or should they be excluded from fine-grained analyses?
- KY routes 059-I-0275-000 and 059-I-0275-010 appear to be the same physical route under two RouteIDs — worth investigating.
- Cross-RouteID spatial concurrency (geometry-based) not yet attempted.
- Consider flagging/excluding long-section routes in downstream pavement condition aggregation.

### Files Created

- `output/long_sections_flagged.csv` — all sections ≥ 50 miles among interstate-eligible routes
