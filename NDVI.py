# Script to calculate the NDVI (Normalized Difference Vegetation Index)

# Import modules needet for the scipt to run
import arcpy
from arcpy.sa import *

# Set Path for Input and Output
PathGDB =  r"Path\to\GDB"
PathOutPrefix = r"Path\to\GDB\NDVI_"

# Set Workspace
arcpy.env.workspace = PfadGDB

# Create list of input rasters
rasterList = arcpy.ListDatasets()
print(rasterList)

# Calulate CIg for every raster in list
for r in rasterList:
    ndvi_raster = arcpy.sa.NDVI(r, 
                                nir_band_id = 8, 
                                red_band_id = 4)
    ndvi_raster.save(PathOutPrefix +  str(r))


