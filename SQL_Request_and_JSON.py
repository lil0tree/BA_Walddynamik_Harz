# Script to extract spectral signatures from tree species and export them as an JSON

# Import modules needed for the script to run
import sqlite3
import json
import struct
from arcpy.ia import ClassifyRasterUsingSpectra

# Connect to the SQLite database
conn = sqlite3.connect(r"Path\to\SQL")

# Set spatial bounding box for filtering to AOI
X_MIN, X_MAX = 10.17, 10.73
Y_MIN, Y_MAX = 51.58, 51.94

# Set default day of year range for filtering
DOY_MIN, DOY_MAX = 152, 273

# Define day of year ranges for each month
MONTH_RANGES = {
    "Jun": (152, 181),
    "Jul": (182, 212),
    "Aug": (213, 243),
    "Sep": (244, 273),
}

# Define month number for each month
MONTH_NUM = {"Jun": "06", "Jul": "07", "Aug": "08", "Sep": "09"}

# Function to get day of year range for a given month
def selectMonth(month):
    DOY_MIN, DOY_MAX = MONTH_RANGES[month]
    return DOY_MIN, DOY_MAX

# Set active day of year range based on selected month
DOY_MIN, DOY_MAX = selectMonth("Jun")

# SQL query to select tree species and spectral data within spatial and temporal bounds
SQL_QUERY = f"""
    SELECT species, boa, qai, time, doy
    FROM data
    WHERE X_WGS84 BETWEEN {X_MIN} AND {X_MAX}
      AND Y_WGS84 BETWEEN {Y_MIN} AND {Y_MAX}
      AND is_pure = 1
      AND (disturbance_year = 0 OR disturbance_year IS NULL)
      AND doy BETWEEN {DOY_MIN} AND {DOY_MAX}
"""

# Execute SQL query and fetch all results
rec = conn.execute(SQL_QUERY).fetchall()

# Map species ID to species name
typNames = {
    10: "Norway Spruce",
    19: "other Spruces",
    100: "Beech",
    160: "Black locust"}

# Set number of spectral bands in the dataset
DATASET_NUM_BANDS = 10

# Function unpack binary BOA data to list of spectral band values
def extractSpectra(boa):
    return list(struct.unpack(f'<{DATASET_NUM_BANDS}h', boa))

# Create empty list to store tree species and their spectral signatures
treeList = []

# Define function to append a tree entry to treeList
def addTree(typ,spectraInfo):
    treeList.append((typ,spectraInfo))

# Create empty list to track how many samples per species have been added
speList = []

# Set the year to filter records by
filterYear = 2019

# Extract spectral signatures for each species, limited to 6 samples per species
for species, boa, qai, time, doy in rec:
    year = datetime.date.fromtimestamp(time).year
    if filterYear != year:
        continue  
    
    spectra = extractSpectra(boa)
    
    if speList.count(species) < 6:
        addTree(typNames[species],spectra)
    
    speList.append(species)

# Print the total sample count per species
for typ in set(speList):
    count = speList.count(typ)
    print("Typ:", typNames[typ], ", Count:", count)

# Define ArcGIS band names and their mapping to dataset band indices
ARCGIS_BAND_NAMES = ["B02", "B03", "B04", "B05", "B06", "B07", "B08", "B08A", "B11", "B12"]
ARCGIS_TO_DATASET = {"B02": 0, "B03": 1, "B04": 2, "B05": 3,
    "B06": 4, "B07": 5, "B08": 6, "B08A": 7, "B11": 8, "B12": 9}

# Define function to convert treeList to JSON file (Writen with Claude AI)
def treeList_to_json(treeList, output_path):
    endmembers = []
    for name, spectra in treeList:
        profile = [spectra[ARCGIS_TO_DATASET[bn]] for bn in ARCGIS_BAND_NAMES]
        endmembers.append({
            "EndmemberID": len(endmembers) + 1,
            "EndmemberName": name,
            "SpectralProfile": profile
        })
    json_def = {
        "EsriEndmemberDefinitionFile": 0,
        "FileVersion": 1,
        "NumberOfEndmembers": len(endmembers),
        "NumberOfBands": NUM_BANDS,
        "Endmembers": endmembers
    }
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(json_def, f, indent=2, ensure_ascii=False)
    print(f"JSON geschrieben: {output_path}")
    print(f"Endmember: {len(endmembers)}")
    print(f"Baender ({NUM_BANDS}): {ARCGIS_BAND_NAMES}")
    for e in endmembers:
        mapping = ", ".join(f"{bn}={v}" for bn, v in zip(ARCGIS_BAND_NAMES, e["SpectralProfile"]))
        print(f"  {e['EndmemberID']}: {e['EndmemberName']} -> {mapping}")

# Export treeList as JSON file (Writen with Claude AI)
treeList_to_json(treeList, "treeList_endmemberOhne.json")
