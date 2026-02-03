#!/usr/bin/env python3
"""
ETL Configuration for HPMS National Dataset
Contains field mappings, type definitions, and transformation rules.
"""

# =============================================================================
# FIELD NAME NORMALIZATION MAPPING
# =============================================================================
# Maps variant field names to canonical UPPERCASE names
# Format: 'source_name': 'TARGET_NAME'

FIELD_NAME_MAPPING = {
    # Michigan mixed-case variants -> UPPERCASE
    'AADT_Combination': 'AADT_COMBINATION',
    'AADT_Single_Unit': 'AADT_SINGLE_UNIT',
    'Access_Control': 'ACCESS_CONTROL',
    'At_Grade_Other': 'AT_GRADE_OTHER',
    'Base_Thickness': 'BASE_THICKNESS',
    'Base_Type': 'BASE_TYPE',
    'Counter_Peak_Lanes': 'COUNTER_PEAK_LANES',
    'County_Id': 'COUNTY_ID',
    'Cracking_Percent': 'CRACKING_PERCENT',
    'Curves_A': 'CURVES_A',
    'Curves_B': 'CURVES_B',
    'Curves_C': 'CURVES_C',
    'Curves_D': 'CURVES_D',
    'Curves_E': 'CURVES_E',
    'Curves_F': 'CURVES_F',
    'Dir_Factor': 'DIR_FACTOR',
    'Dir_Through_Lanes': 'DIR_THROUGH_LANES',
    'FacilityType': 'FACILITY_TYPE',
    'Faulting': 'FAULTING',
    'F_System': 'F_SYSTEM',
    'Future_AADT': 'FUTURE_AADT',
    'Future_AADT_Year': 'FUTURE_AADT_YEAR',
    'Grades_A': 'GRADES_A',
    'Grades_B': 'GRADES_B',
    'Grades_C': 'GRADES_C',
    'Grades_D': 'GRADES_D',
    'Grades_E': 'GRADES_E',
    'Grades_F': 'GRADES_F',
    'Is_Restricted': 'IS_RESTRICTED',
    'K_Factor': 'K_FACTOR',
    'Lane_Width': 'LANE_WIDTH',
    'Last_Overlay_Thickness': 'LAST_OVERLAY_THICKNESS',
    'Maintenance_Operations': 'MAINTENANCE_OPERATIONS',
    'Managed_Lanes': 'MANAGED_LANES',
    'ManagedLanes_Type': 'MANAGED_LANES_TYPE',
    'Median_Type': 'MEDIAN_TYPE',
    'Median_Width': 'MEDIAN_WIDTH',
    'Number_Signals': 'NUMBER_SIGNALS',
    'Ownership': 'OWNERSHIP',
    'PCT_DH_Combination': 'PCT_DH_COMBINATION',
    'Pct_Green_Time': 'PCT_GREEN_TIME',
    'Pct_Pass_Sight': 'PCT_PASS_SIGHT',
    'Peak_Lanes': 'PEAK_LANES',
    'Peak_Parking': 'PEAK_PARKING',
    'RouteId': 'ROUTE_ID',
    'Route_Number': 'ROUTE_NUMBER',
    'Route_Qualifier': 'ROUTE_QUALIFIER',
    'Route_Signing': 'ROUTE_SIGNING',
    'Rutting': 'RUTTING',
    'Shoulder_Type': 'SHOULDER_TYPE',
    'Shoulder_Width_R': 'SHOULDER_WIDTH_R',
    'Shoulder_Width_L': 'SHOULDER_WIDTH_L',
    'Signal_Type': 'SIGNAL_TYPE',
    'Soil_Type': 'SOIL_TYPE',
    'Speed_Limit': 'SPEED_LIMIT',
    'StateId': 'STATE_ID',
    'Stop_Signs': 'STOP_SIGNS',
    'Structure_Type': 'STRUCTURE_TYPE',
    'Surface_Type': 'SURFACE_TYPE',
    'Terrain_Type': 'TERRAIN_TYPE',
    'Thickness_Flexible': 'THICKNESS_FLEXIBLE',
    'Thickness_Rigid': 'THICKNESS_RIGID',
    'Through_Lanes': 'THROUGH_LANES',
    'Toll_Id': 'TOLL_ID',
    'Travel_Time_Code': 'TRAVEL_TIME_CODE',
    'Turn_Lanes_L': 'TURN_LANES_L',
    'Turn_Lanes_R': 'TURN_LANES_R',
    'Urban_Id': 'URBAN_ID',
    'Widening_Obsticles': 'WIDENING_OBSTACLES',  # Also fix typo
    'Widening_Potential': 'WIDENING_POTENTIAL',
    'Year_Last_Construction': 'YEAR_LAST_CONSTRUCTION',
    'Year_Last_Improvement': 'YEAR_LAST_IMPROVEMENT',

    # Michigan-only unique fields (keep but normalize case)
    'Cracking_Percent_VD': 'CRACKING_PERCENT_VD',
    'Cracking_Percent_VT': 'CRACKING_PERCENT_VT',
    'Faulting_VD': 'FAULTING_VD',
    'Faulting_VT': 'FAULTING_VT',
    'IRI_VD': 'IRI_VD',
    'IRI_VT': 'IRI_VT',
    'PSR_VD': 'PSR_VD',
    'PSR_VT': 'PSR_VT',
    'Rutting_VD': 'RUTTING_VD',
    'Rutting_VT': 'RUTTING_VT',
    'PCT_DH_Single': 'PCT_DH_SINGLE_UNIT',  # Map to standard name
    'Sample_Id': 'SAMPLE_ID',
    'Route_Name': 'ROUTE_NAME',
    'Strahnet_Type': 'STRAHNET_TYPE',

    # Missouri variant
    'Route_ID': 'ROUTE_ID',

    # Standard fields that need normalization
    'RouteID': 'ROUTE_ID',
    'StateID': 'STATE_ID',
    'DataYear': 'DATA_YEAR',
    'BeginPoint': 'BEGIN_POINT',
    'EndPoint': 'END_POINT',
    'Shape_Length': 'SHAPE_LENGTH',

    # Typos in source data
    'SOUTE_NUMBER': 'ROUTE_NUMBER',  # NJ typo
    'SHOUDER_WIDTH_L': 'SHOULDER_WIDTH_L',  # Typo in most states
    'WIDENING_OBSTICLES': 'WIDENING_OBSTACLES',  # Typo -> correct spelling

    # Extra fields
    'COUNTY_ID_1': 'COUNTY_ID_ALT',  # VT extra field
}

# =============================================================================
# TARGET SCHEMA DEFINITION
# =============================================================================
# Defines the canonical field names and their target data types
# Types: 'int', 'float', 'str', 'datetime', 'bool'

TARGET_SCHEMA = {
    # Core identifiers
    'DATA_YEAR': 'int',
    'STATE_ID': 'int',
    'ROUTE_ID': 'str',
    'BEGIN_POINT': 'float',
    'END_POINT': 'float',

    # Classification
    'F_SYSTEM': 'int',
    'FACILITY_TYPE': 'int',
    'NHS': 'int',
    'OWNERSHIP': 'int',
    'URBAN_ID': 'int',
    'COUNTY_ID': 'int',
    'COUNTY_ID_ALT': 'int',

    # Traffic
    'AADT': 'int',
    'AADT_DATE': 'str',  # Keep as string, varied formats
    'AADT_SINGLE_UNIT': 'int',
    'AADT_COMBINATION': 'int',
    'K_FACTOR': 'float',
    'DIR_FACTOR': 'float',
    'FUTURE_AADT': 'int',
    'FUTURE_AADT_YEAR': 'int',
    'PCT_DH_SINGLE_UNIT': 'float',
    'PCT_DH_COMBINATION': 'float',

    # Lanes
    'THROUGH_LANES': 'int',
    'DIR_THROUGH_LANES': 'int',
    'PEAK_LANES': 'int',
    'COUNTER_PEAK_LANES': 'int',
    'TURN_LANES_L': 'int',
    'TURN_LANES_R': 'int',
    'LANE_WIDTH': 'float',

    # Managed lanes
    'MANAGED_LANES': 'int',
    'MANAGED_LANES_TYPE': 'int',
    'TOLL_ID': 'str',

    # Median/Shoulder
    'MEDIAN_TYPE': 'int',
    'MEDIAN_WIDTH': 'float',
    'SHOULDER_TYPE': 'int',
    'SHOULDER_WIDTH_R': 'float',
    'SHOULDER_WIDTH_L': 'float',

    # Signals/Signs
    'SIGNAL_TYPE': 'int',
    'PCT_GREEN_TIME': 'float',
    'NUMBER_SIGNALS': 'int',
    'STOP_SIGNS': 'int',
    'AT_GRADE_OTHER': 'int',

    # Access/Speed
    'ACCESS_CONTROL': 'int',
    'SPEED_LIMIT': 'int',
    'IS_RESTRICTED': 'int',

    # Pavement condition
    'IRI': 'float',
    'IRI_DATE': 'str',
    'PSR': 'float',
    'RUTTING': 'float',
    'FAULTING': 'float',
    'CRACKING_PERCENT': 'float',
    'SURFACE_TYPE': 'int',

    # Michigan pavement extras
    'IRI_VD': 'float',
    'IRI_VT': 'float',
    'PSR_VD': 'float',
    'PSR_VT': 'float',
    'RUTTING_VD': 'float',
    'RUTTING_VT': 'float',
    'FAULTING_VD': 'float',
    'FAULTING_VT': 'float',
    'CRACKING_PERCENT_VD': 'float',
    'CRACKING_PERCENT_VT': 'float',

    # Pavement structure
    'YEAR_LAST_IMPROVEMENT': 'int',
    'YEAR_LAST_CONSTRUCTION': 'int',
    'LAST_OVERLAY_THICKNESS': 'float',
    'THICKNESS_RIGID': 'float',
    'THICKNESS_FLEXIBLE': 'float',
    'BASE_TYPE': 'int',
    'BASE_THICKNESS': 'float',
    'SOIL_TYPE': 'int',

    # Widening
    'WIDENING_POTENTIAL': 'int',
    'WIDENING_OBSTACLES': 'int',

    # Curves
    'CURVES_A': 'float',
    'CURVES_B': 'float',
    'CURVES_C': 'float',
    'CURVES_D': 'float',
    'CURVES_E': 'float',
    'CURVES_F': 'float',

    # Terrain/Grades
    'TERRAIN_TYPE': 'int',
    'GRADES_A': 'float',
    'GRADES_B': 'float',
    'GRADES_C': 'float',
    'GRADES_D': 'float',
    'GRADES_E': 'float',
    'GRADES_F': 'float',
    'PCT_PASS_SIGHT': 'float',

    # Route info
    'ROUTE_SIGNING': 'int',
    'ROUTE_NUMBER': 'str',
    'ROUTE_QUALIFIER': 'int',
    'ROUTE_NAME': 'str',

    # Other
    'TRAVEL_TIME_CODE': 'int',
    'STRUCTURE_TYPE': 'int',
    'IS_SAMPLE': 'int',
    'SAMPLE_ID': 'str',
    'PEAK_PARKING': 'int',
    'MAINTENANCE_OPERATIONS': 'int',

    # Michigan-only
    'NHFN': 'int',
    'NN': 'int',
    'STRAHNET_TYPE': 'int',

    # Geometry
    'SHAPE_LENGTH': 'float',

    # Generic fields (will be dropped or kept as-is)
    'Field6': 'str',
    'Field7': 'str',
    'Field8': 'str',
    'Field14': 'str',
    'Field15': 'str',
    'Field16': 'str',
    'Field79': 'str',
    'Field80': 'str',
    'Field81': 'str',
}

# =============================================================================
# VALUE NORMALIZATION RULES
# =============================================================================

# Values to treat as NULL
NULL_VALUES = {'NULL', 'null', 'Null', '', 'None', 'none', 'NA', 'N/A', 'n/a'}

# Fields that should NOT have .0 stripped (they are truly floats)
FLOAT_FIELDS = {
    'BEGIN_POINT', 'END_POINT', 'K_FACTOR', 'DIR_FACTOR',
    'PCT_DH_SINGLE_UNIT', 'PCT_DH_COMBINATION', 'LANE_WIDTH',
    'MEDIAN_WIDTH', 'SHOULDER_WIDTH_R', 'SHOULDER_WIDTH_L',
    'PCT_GREEN_TIME', 'IRI', 'PSR', 'RUTTING', 'FAULTING',
    'CRACKING_PERCENT', 'LAST_OVERLAY_THICKNESS', 'THICKNESS_RIGID',
    'THICKNESS_FLEXIBLE', 'BASE_THICKNESS', 'CURVES_A', 'CURVES_B',
    'CURVES_C', 'CURVES_D', 'CURVES_E', 'CURVES_F', 'GRADES_A',
    'GRADES_B', 'GRADES_C', 'GRADES_D', 'GRADES_E', 'GRADES_F',
    'PCT_PASS_SIGHT', 'SHAPE_LENGTH', 'IRI_VD', 'IRI_VT', 'PSR_VD',
    'PSR_VT', 'RUTTING_VD', 'RUTTING_VT', 'FAULTING_VD', 'FAULTING_VT',
    'CRACKING_PERCENT_VD', 'CRACKING_PERCENT_VT'
}

# =============================================================================
# STATE INFORMATION
# =============================================================================

# FIPS codes for states (for reference)
STATE_FIPS = {
    'AL': 1, 'AK': 2, 'AZ': 4, 'AR': 5, 'CA': 6, 'CO': 8, 'CT': 9, 'DE': 10,
    'DC': 11, 'FL': 12, 'GA': 13, 'HI': 15, 'ID': 16, 'IL': 17, 'IN': 18,
    'IA': 19, 'KS': 20, 'KY': 21, 'LA': 22, 'ME': 23, 'MD': 24, 'MA': 25,
    'MI': 26, 'MN': 27, 'MS': 28, 'MO': 29, 'MT': 30, 'NE': 31, 'NV': 32,
    'NH': 33, 'NJ': 34, 'NM': 35, 'NY': 36, 'NC': 37, 'ND': 38, 'OH': 39,
    'OK': 40, 'OR': 41, 'PA': 42, 'RI': 44, 'SC': 45, 'SD': 46, 'TN': 47,
    'TX': 48, 'UT': 49, 'VT': 50, 'VA': 51, 'WA': 53, 'WV': 54, 'WI': 55,
    'WY': 56, 'PR': 72
}
