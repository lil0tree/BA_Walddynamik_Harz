# Script to extract statistical values from vegetationindices

# Import modules needed for the scipt to run
import arcpy
import pandas as pd
from arcpy.sa import ZonalStatisticsAsTable

# Set Paths for Input and Output
PathGDB =  r"Path\to\GDB"
PathAOI = r"Path\to\GDB\AOI"
PathOutTablePrefixAll = r"Path\to\GDB\ALL_ZonalStatistic_"
PathOutTablePrefixP75 = r"Path\to\GDB\P75_ZonalStatistic_"
PathOutTablePrefixP25 = r"Path\to\GDB\P25_ZonalStatistic_"
PathExcel = r"Path\to\GDB\Index_Statistic.xlsx"

# Set Workspace
arcpy.env.workspace = PathGDB

# Create list of input rasters
rasterList = arcpy.ListRasters("Cliped_*")# Filter for raster prefix
print(rasterList)

# Calculate zonal statistic (statistics_type = "ALL") to get: "MIN", "MAX", "MEAN", "STD", "MEDIAN"
for r in rasterList:
    ZonalStatisticsAsTable(in_zone_data = PathAOI, 
                           zone_field = "NAM", 
                           in_value_raster = r, 
                           out_table = PathOutTablePrefixAll +  str(r), 
                           ignore_nodata = True, 
                           statistics_type = "ALL")

# Calculate zonal statistic (statistics_type = "PERCENTILE",percentile_values = 75) to get: "PCT75"
for r in rasterList:
    ZonalStatisticsAsTable(in_zone_data = PathAOI, 
                           zone_field = "NAM", 
                           in_value_raster = r, 
                           out_table = PathOutTablePrefixP75 +  str(r), 
                           ignore_nodata = True, 
                           statistics_type = "PERCENTILE",
                           percentile_values = 75)


# Calculate zonal statistic (statistics_type = "PERCENTILE",percentile_values = 25) to get: "PCT25"
for r in rasterList:
    ZonalStatisticsAsTable(in_zone_data = PathAOI, 
                           zone_field = "NAM", 
                           in_value_raster = r, 
                           out_table = PathOutTablePrefixP25 +  str(r), 
                           ignore_nodata = True, 
                           statistics_type = "PERCENTILE",
                           percentile_values = 25)

# Create empty list to paste all statistical values into
alle_daten = [] 

# List all zonal statistic tables with prefix "All"
tabellenList = arcpy.ListTables("ALL*")

# Create List with the names of the statistical values
fields = ["NAM", "MIN", "MAX", "MEAN", "STD", "MEDIAN"]  

# Extract statistical values from all lists and append them into "alle_daten" list
for tabelle in tabellenList:   
    with arcpy.da.SearchCursor(tabelle, fields) as cursor:
        for row in cursor:
            alle_daten.append({
                "Jahr" : tabelle[-4:],
                "Zone" : row[0],
                "Min" : row[1],
                "Max" : row[2],
                "Mean" : row[3],
                "Std" : row[4],
                "Median" : row[5],
            })

# List all zonal statistic tables with prefix "P75"
tabellenList = arcpy.ListTables("P75*")

# Create List with the name of the statistical value
fields = ["PCT75"]  

# Extract PCT75 values from P75 tables and append them to the corresponding entries in "alle_daten"
i=0
for tabelle in tabellenList:   
    with arcpy.da.SearchCursor(tabelle, fields) as cursor:
        for row in cursor:
            alle_daten[i]["Percentil75"] = row[0]
            i+=1

# List all zonal statistic tables with prefix "P25"
tabellenList = arcpy.ListTables("P25*")

# Create List with the name of the statistical value
fields = ["PCT25"]  

# Extract PCT25 values from P25 tables and append them to the corresponding entries in "alle_daten"
i=0
for tabelle in tabellenList:   
    with arcpy.da.SearchCursor(tabelle, fields) as cursor:
        for row in cursor:
            alle_daten[i]["Percentil25"] = row[0]
            i+=1

# Create a dataframe out of the "alle_daten" list
df = pd.DataFrame(alle_daten)

# Create excel table out of dataframe
df.to_excel(PathExcel, index=False)


