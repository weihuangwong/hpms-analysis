# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

### Introduction

This is a development environment for working with geospatial highway data, specifically the Highway Performance Monitoring System (HPMS) 2023 dataset in ESRI File Geodatabase format.

### Workflow

Claude should keep a log of its interaction with user and the actions it undertook in each session. Logs should be saved in `logs/`. The purpose of these logs are for reference by Claude in future sessions. The logs serve as a sort of "lab notebook." Each log should have a date/timestamp in its filename. Prior to beginning any session, review the logs.

## Data Structure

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
