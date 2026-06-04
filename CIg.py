# Script to calculate the CIg (Chlorphyll Index) 

# Import modules needet for the scipt to run
import arcpy
from arcpy.sa import *

# Set Path for Input and Output
PathGDB =  r"Path\to\GDB"
PathOutPrefix = r"Path\to\GDB\CIg_"

# Set Workspace
arcpy.env.workspace = PfadGDB

# Create list of input rasters
rasterList = arcpy.ListDatasets()
print(rasterList)

# Calulate CIg for every raster in list
for r in rasterList:
    cig_raster = arcpy.sa.CIg(r, 
                                nir_band_id = 8, 
                                green_band_id = 3)
    cig_raster.save(PathOutPrefix +  str(r))

