# Script to calculate the NDMI (Normalized Difference Moisture Index)

# Import modules needet for the scipt to run
import arcpy
from arcpy.sa import *

# Set Path for Input and Output
PathGDB =  r"Path\to\GDB"
PathOutPrefix = r"Path\to\GDB\NDMI_"

# Set Workspace
arcpy.env.workspace = PfadGDB

# Create list of input rasters
rasterList = arcpy.ListDatasets()
print(rasterList)

# Calulate CIg for every raster in list
for r in rasterList:
    ndmi_raster = arcpy.sa.NDMI(r, 
                                nir_band_id = 8, 
                                swir1_band_id = 10)
    ndmi_raster.save(PathOutPrefix +  str(r))


