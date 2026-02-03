"""
HPMS Road Segment Visualization - Flask Backend
Serves road segment data from HPMS 2023 Geodatabase as GeoJSON
"""

import json
from flask import Flask, jsonify, request, send_from_directory
import pyogrio
import pandas as pd
import warnings

# Suppress pyogrio warnings about measured geometry types
warnings.filterwarnings('ignore', message='Measured.*geometry types')

app = Flask(__name__)

# Path to the geodatabase (relative to project root)
import os
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GDB_PATH = os.path.join(PROJECT_ROOT, 'data', 'HPMS2023.gdb')

# State abbreviation to FIPS code and name mapping
STATE_INFO = {
    "AL": {"fips": "01", "name": "Alabama"},
    "AK": {"fips": "02", "name": "Alaska"},
    "AZ": {"fips": "04", "name": "Arizona"},
    "AR": {"fips": "05", "name": "Arkansas"},
    "CA": {"fips": "06", "name": "California"},
    "CO": {"fips": "08", "name": "Colorado"},
    "CT": {"fips": "09", "name": "Connecticut"},
    "DE": {"fips": "10", "name": "Delaware"},
    "DC": {"fips": "11", "name": "District of Columbia"},
    "FL": {"fips": "12", "name": "Florida"},
    "GA": {"fips": "13", "name": "Georgia"},
    "HI": {"fips": "15", "name": "Hawaii"},
    "ID": {"fips": "16", "name": "Idaho"},
    "IL": {"fips": "17", "name": "Illinois"},
    "IN": {"fips": "18", "name": "Indiana"},
    "IA": {"fips": "19", "name": "Iowa"},
    "KS": {"fips": "20", "name": "Kansas"},
    "KY": {"fips": "21", "name": "Kentucky"},
    "LA": {"fips": "22", "name": "Louisiana"},
    "ME": {"fips": "23", "name": "Maine"},
    "MD": {"fips": "24", "name": "Maryland"},
    "MA": {"fips": "25", "name": "Massachusetts"},
    "MI": {"fips": "26", "name": "Michigan"},
    "MN": {"fips": "27", "name": "Minnesota"},
    "MS": {"fips": "28", "name": "Mississippi"},
    "MO": {"fips": "29", "name": "Missouri"},
    "MT": {"fips": "30", "name": "Montana"},
    "NE": {"fips": "31", "name": "Nebraska"},
    "NV": {"fips": "32", "name": "Nevada"},
    "NH": {"fips": "33", "name": "New Hampshire"},
    "NJ": {"fips": "34", "name": "New Jersey"},
    "NM": {"fips": "35", "name": "New Mexico"},
    "NY": {"fips": "36", "name": "New York"},
    "NC": {"fips": "37", "name": "North Carolina"},
    "ND": {"fips": "38", "name": "North Dakota"},
    "OH": {"fips": "39", "name": "Ohio"},
    "OK": {"fips": "40", "name": "Oklahoma"},
    "OR": {"fips": "41", "name": "Oregon"},
    "PA": {"fips": "42", "name": "Pennsylvania"},
    "RI": {"fips": "44", "name": "Rhode Island"},
    "SC": {"fips": "45", "name": "South Carolina"},
    "SD": {"fips": "46", "name": "South Dakota"},
    "TN": {"fips": "47", "name": "Tennessee"},
    "TX": {"fips": "48", "name": "Texas"},
    "UT": {"fips": "49", "name": "Utah"},
    "VT": {"fips": "50", "name": "Vermont"},
    "VA": {"fips": "51", "name": "Virginia"},
    "WA": {"fips": "53", "name": "Washington"},
    "WV": {"fips": "54", "name": "West Virginia"},
    "WI": {"fips": "55", "name": "Wisconsin"},
    "WY": {"fips": "56", "name": "Wyoming"},
    "PR": {"fips": "72", "name": "Puerto Rico"}
}

# States that use generic field names (Field6 = F_SYSTEM, etc.)
STATES_WITH_GENERIC_FIELDS = {"RI", "CT", "NH", "ME", "HI", "NM", "KS"}

# F_System classification descriptions
F_SYSTEM_LABELS = {
    1: "Interstate",
    2: "Principal Arterial - Other Freeways & Expressways",
    3: "Principal Arterial - Other",
    4: "Minor Arterial",
    5: "Major Collector",
    6: "Minor Collector",
    7: "Local"
}

# Cache for available layers and column info
_layers_cache = None
_state_layers = None
_column_cache = {}


def get_available_layers():
    """Get list of available layers in the geodatabase."""
    global _layers_cache
    if _layers_cache is None:
        _layers_cache = pyogrio.list_layers(GDB_PATH)
    return _layers_cache


def get_state_layers():
    """Build mapping of state codes to layer names."""
    global _state_layers
    if _state_layers is None:
        layers = get_available_layers()
        _state_layers = {}

        for layer_name, layer_type in layers:
            # Parse HPMS_FULL_XX_2023 format
            if layer_name.startswith("HPMS_FULL_") and layer_name.endswith("_2023"):
                abbrev = layer_name[10:-5]  # Extract XX from HPMS_FULL_XX_2023
                if abbrev in STATE_INFO:
                    _state_layers[abbrev] = {
                        "layer": layer_name,
                        "abbrev": abbrev,
                        "fips": STATE_INFO[abbrev]["fips"],
                        "name": STATE_INFO[abbrev]["name"]
                    }

    return _state_layers


def get_column_info(layer_name):
    """Get and cache column information for a layer."""
    global _column_cache
    if layer_name not in _column_cache:
        gdf_sample = pyogrio.read_dataframe(
            GDB_PATH,
            layer=layer_name,
            max_features=1,
            read_geometry=False
        )
        _column_cache[layer_name] = gdf_sample.columns.tolist()
    return _column_cache[layer_name]


def get_f_system_column(columns):
    """
    Get the F_SYSTEM column name based on available columns.
    - Michigan uses mixed case (F_System)
    - Some states use generic Field6
    - Most use F_SYSTEM
    """
    if "F_SYSTEM" in columns:
        return "F_SYSTEM"
    elif "F_System" in columns:
        return "F_System"
    elif "Field6" in columns:
        # Some states use generic field names - Field6 is F_SYSTEM position
        return "Field6"
    return None


@app.route("/")
def index():
    """Serve the frontend HTML."""
    return send_from_directory(".", "index.html")


@app.route("/api/states")
def get_states():
    """Return list of available states with their names."""
    state_layers = get_state_layers()

    states = []
    for abbrev, info in state_layers.items():
        states.append({
            "code": abbrev,
            "fips": info["fips"],
            "name": info["name"],
            "layer": info["layer"]
        })

    # Sort by state name
    states.sort(key=lambda x: x["name"])
    return jsonify(states)


@app.route("/api/f_systems/<state_code>")
def get_f_systems(state_code):
    """Return available F_System values for a state."""
    state_layers = get_state_layers()

    if state_code not in state_layers:
        return jsonify({"error": f"State {state_code} not found"}), 404

    layer_name = state_layers[state_code]["layer"]

    try:
        columns = get_column_info(layer_name)
        f_sys_col = get_f_system_column(columns)

        if f_sys_col is None:
            return jsonify({"error": "F_SYSTEM column not found"}), 500

        # Read only F_SYSTEM column to find unique values
        gdf = pyogrio.read_dataframe(
            GDB_PATH,
            layer=layer_name,
            read_geometry=False
        )

        # Get unique values, handle NULL
        unique_values = gdf[f_sys_col].dropna().unique().tolist()

        # Convert to integers where possible
        f_systems = []
        has_null = gdf[f_sys_col].isna().any()

        for val in unique_values:
            try:
                int_val = int(float(val))
                if 1 <= int_val <= 7:
                    f_systems.append({
                        "value": int_val,
                        "label": F_SYSTEM_LABELS.get(int_val, f"Unknown ({int_val})")
                    })
            except (ValueError, TypeError):
                # Handle 'NULL' string
                if str(val).upper() == 'NULL':
                    has_null = True

        # Sort by value and remove duplicates
        seen = set()
        unique_f_systems = []
        for fs in sorted(f_systems, key=lambda x: x["value"]):
            if fs["value"] not in seen:
                seen.add(fs["value"])
                unique_f_systems.append(fs)

        # Add NULL option if present
        if has_null:
            unique_f_systems.append({
                "value": "NULL",
                "label": "Unclassified (NULL)"
            })

        return jsonify(unique_f_systems)

    except Exception as e:
        import traceback
        return jsonify({"error": str(e), "traceback": traceback.format_exc()}), 500


@app.route("/api/roads/<state_code>")
def get_roads(state_code):
    """Return road segments as GeoJSON for the specified state and F_System values."""
    state_layers = get_state_layers()

    if state_code not in state_layers:
        return jsonify({"error": f"State {state_code} not found"}), 404

    layer_name = state_layers[state_code]["layer"]

    # Get F_System filter from query params
    f_systems_param = request.args.get("f_systems", "")
    if not f_systems_param:
        return jsonify({"error": "f_systems parameter required"}), 400

    # Parse F_System values
    f_system_values = []
    include_null = False
    for val in f_systems_param.split(","):
        val = val.strip()
        if val.upper() == "NULL":
            include_null = True
        else:
            try:
                f_system_values.append(int(val))
            except ValueError:
                pass

    # Get optional limit parameter (default 50000 for performance)
    limit = request.args.get("limit", 50000, type=int)
    limit = min(limit, 100000)  # Cap at 100k features

    try:
        # Get column info
        columns = get_column_info(layer_name)
        f_sys_col = get_f_system_column(columns)
        if f_sys_col is None:
            return jsonify({"error": "F_SYSTEM column not found"}), 500

        # Map common column names
        route_col = "RouteID" if "RouteID" in columns else "ROUTE_ID"
        begin_col = "BeginPoint" if "BeginPoint" in columns else "BEGIN_POINT"
        end_col = "EndPoint" if "EndPoint" in columns else "END_POINT"

        # Build SQL WHERE clause for efficient filtering
        where_clauses = []
        if f_system_values:
            # Build IN clause with string values (F_SYSTEM is stored as string)
            values_str = ", ".join([f"'{v}'" for v in f_system_values])
            where_clauses.append(f"{f_sys_col} IN ({values_str})")

        if include_null:
            where_clauses.append(f"{f_sys_col} IS NULL OR {f_sys_col} = 'NULL'")

        if where_clauses:
            where = " OR ".join([f"({c})" for c in where_clauses])
        else:
            return jsonify({"type": "FeatureCollection", "features": []})

        # Read filtered data using WHERE clause
        gdf = pyogrio.read_dataframe(
            GDB_PATH,
            layer=layer_name,
            where=where,
            max_features=limit
        )

        # Get total count (approximate - just report what we got)
        total_features = len(gdf)
        limited = total_features >= limit

        # Create standardized output columns
        gdf = gdf.copy()
        gdf["F_SYSTEM_INT"] = gdf[f_sys_col].apply(
            lambda x: int(float(x)) if pd.notna(x) and str(x).upper() != 'NULL' else None
        )

        # Select and rename columns for output
        output_cols = ["geometry", "F_SYSTEM_INT"]
        if route_col in gdf.columns:
            gdf["ROUTE_ID"] = gdf[route_col]
            output_cols.append("ROUTE_ID")
        if begin_col in gdf.columns:
            gdf["BEGIN_POINT"] = gdf[begin_col]
            output_cols.append("BEGIN_POINT")
        if end_col in gdf.columns:
            gdf["END_POINT"] = gdf[end_col]
            output_cols.append("END_POINT")

        gdf_output = gdf[output_cols]

        # Convert to GeoJSON
        geojson = json.loads(gdf_output.to_json())

        # Add metadata
        geojson["metadata"] = {
            "state": state_code,
            "state_name": state_layers[state_code]["name"],
            "total_features": total_features,
            "returned_features": len(gdf_output),
            "limited": limited
        }

        return jsonify(geojson)

    except Exception as e:
        import traceback
        return jsonify({"error": str(e), "traceback": traceback.format_exc()}), 500


if __name__ == "__main__":
    print("Starting HPMS Road Visualization Server...")
    print("Open http://localhost:8888 in your browser")
    app.run(host="0.0.0.0", port=8888, debug=True)
