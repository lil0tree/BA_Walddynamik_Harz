# Script to calculate diversity indices

# Import modules needet for the scipt to run
import arcpy
from arcpy.sa import *
import numpy as np
import os

# Set Paths for Input
EEA =  r"Path\to\GDB\EEA_ecosystemTypes"
ListAOI = [r"Path\to\GDB\Nationalpark_Harz", r"Path\to\GDB\Forstflächen"] 
PathGDB = r"Path\to\GDB"

# Set Workspace
arcpy.env.workspace = PathGDB

# Function to create an array out of the selection from raster 
def selectToArray(raster,AOI):
    selection = arcpy.sa.ExtractByMask(raster, AOI)
    arr = arcpy.RasterToNumPyArray (selection, nodata_to_value = 0)# Setting noData Value to 0
    arr = arr[arr > 0] # Filtering out all zeros to only have numbers with values
    #arr = arr[arr < 666] # To execute this script on the treedataset, the 666 also has to be filtert out
    return arr

# Function to calculate the Simpson index
def simpsonIndex(arr):
    ID,count = np.unique(arr, return_counts=True)
    pixelSum = len(arr)
    a = 0 
    for c in count:
        a += (c*(c-1))/(pixelSum*(pixelSum-1))
    D = 1-a
    return D    

# Function to calculate the Shannon-Wiener index
def shannonWienerIndex(arr):
    ID,count = np.unique(arr, return_counts=True)
    pixelSum = len(arr)
    b = 0
    for c in count:
        Pi = c/pixelSum
        b += Pi * np.log(Pi)
    H = -b
    return H    

# Calculating both indices for both areas of interest
for AOI in ListAOI:
    arr = selectToArray(EEA,AOI)
    D = simpsonIndex(arr)
    H = shannonWienerIndex(arr)
    print(AOI,D,H)


