# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

### Introduction

This is a development environment for working with geospatial highway data, specifically the Highway Performance Monitoring System (HPMS) 2023 dataset in ESRI File Geodatabase format.

### Workflow

Claude should keep a log of its interaction with user and the actions it undertook in each session. Logs should be saved in `logs/`. The purpose of these logs are for reference by Claude in future sessions. The logs serve as a sort of "lab notebook." Each log should have a date/timestamp in its filename. Prior to beginning any session, review the logs.

## Data Structure

### National Parquet (preferred for attribute analysis)

- Location: `output/hpms_national.parquet`
- Size: ~603 MB, 17,449,932 rows, 110 columns
- Contents: All 52 feature classes combined with canonical field names (ETL applied in Feb 2026)
- **Use this for any analysis that doesn't require geometry.** Only go back to the GDB for spatial/geometry work.
- Key columns: `STATE_ID` (int), `ROUTE_ID` (str), `BEGIN_POINT` (float, miles), `END_POINT` (float, miles), `F_SYSTEM` (float — compare with `== 1.0`, not `== 1`)
- Schema documented in `output/hpms_national_schema.json`; ETL config in `code/etl_config.py`

### HPMS Geodatabase

- Location: `data/HPMS2023.gdb/`
- Format: ESRI File Geodatabase (.gdb)
- Size: ~4.35 GB compressed, ~12 GB uncompressed
- Contents: Highway performance monitoring data including road geometries, attributes, and metadata
- The geodatabase contains multiple feature classes and tables stored in binary format (.gdbtable, .gdbtablx, .spx files)

### Documentation

- Metadata for the .gdb file is available in `docs/hpms2023_metadata.html`
- The HPMS Field Manual 2016 (PDF) is available in `docs/hpms_field_manual_dec2016.pdf`

### Working with Geodatabases

The HPMS geodatabase is an ESRI File Geodatabase format. To work with this data:

1. You'll need geospatial libraries such as:
   - Python: `fiona`, `geopandas`, `pyogrio`, or `arcpy` (if available)
   - GDAL/OGR command-line tools (may need installation)

2. Common operations:
   - List feature classes: Use `ogrinfo` or equivalent library methods
   - Read geometries and attributes: Use geopandas or fiona
   - Query spatial data: Use spatial indexing (.spx files)

3. File types in the geodatabase:
   - `.gdbtable`: Table data
   - `.gdbtablx`: Table index
   - `.spx`: Spatial index
   - `.atx`: Attribute index
   - `.horizon`: Spatial extent metadata
   - `.gdbindexes`: Index metadata

## Known Data Quality Issues

These were identified during QA/QC and should be kept in mind for downstream analyses:

- **Missouri — coarse section reporting**: Interstate routes in MO have extremely long sections (up to 293 miles per section, sometimes just 1–3 sections per entire route). Affects fine-grained analyses like pavement condition aggregation. See `output/long_sections_flagged.csv`.
- **Mississippi — shared RouteIDs for divided highways**: MS uses the same RouteID for both directions of divided interstates, with each direction's sections covering identical `BEGIN_POINT`–`END_POINT` ranges. This produces apparent milepoint overlap that is a reporting convention, not a data error.
- **Kentucky I-275 duplicate RouteIDs**: Routes `059-I-0275-000` and `059-I-0275-010` appear to be the same physical route under two RouteIDs.
- **Other states with sections ≥ 50 miles** (among interstate-eligible routes): TX, CO, NJ, MN, AL — see `output/long_sections_flagged.csv` for full list.
- **F_SYSTEM stored as float64** in the parquet: use `== 1.0` not `== 1` for comparisons.
