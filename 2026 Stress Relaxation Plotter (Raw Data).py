### Want script to read .xlss within a folder, break them down into digestible lists, and plot the results in a nice manner
import time
time0 = time.time()
# Importing everything that would be needed
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import pathlib as pth
import os
from matplotlib.lines import Line2D
from mpl_toolkits.axes_grid1.inset_locator import inset_axes

directoryPath = os.path.abspath(os.path.dirname(__file__)) # Detect current directory
os.chdir(directoryPath) # Change working directory to current directory
xls_mlist = [] # List of lists of xls data
F_Name = [] # List of file names

# Identify and store all csvs in the directory
for root,dirs,files in os.walk(directoryPath):
    for file in files:
       if file.endswith(".xls"):
           Data=pth.Path(file)
           F_Name.append(file.split(".")[0])
           Vals = pd.ExcelFile(Data)
           xls_mlist.append(Vals)

# Get each sheet as its own data set as part of the data_mlist and do not include the details sheet
sheets_mlist = [] #sheet names
data_mlist = [] #data from sheets

for i in range(len(xls_mlist)):
    sheets = [s for s in xls_mlist[i].sheet_names if s.lower() != "details"]
    sheets_mlist.append(sheets)
    file_data = []
    for j in range(len(sheets_mlist[i])):
        data = xls_mlist[i].parse(sheets_mlist[i][j])
        file_data.append(data.to_numpy())
    data_mlist.append(file_data)

# Delete any data that is less than 0.1 seconds, more than 1800 seconds and normalize it to the first data point at 0.1
# for i in range(len(xls_mlist)):
#     for j in range(len(data_mlist[i])):
#         data_mlist[i][j] = data_mlist[i][j][2:] # skip first three rows, no data
#         df = data_mlist[i][j] # variable name change for ease of reading

#         seconds = df[:, 2] # get all seconds columns (located in 3 row)
#         hits = np.where(seconds > 1)[0] # find index where s => 0.1 for the first time
#         hits2 = np.where(seconds > 1800)[0]
#         if hits.size > 0:
#             data_mlist[i][j] = df[hits[0]:]
#         if hits2.size > 0: 
#             data_mlist[i][j] = df[:hits2[0]]

#         # Now we normalize Modulus
#         InitialVal = data_mlist[i][j][0][6]
#         data_mlist[i][j][:,6] = data_mlist[i][j][:,6]/InitialVal
# # Now we can plot

for i in range(len(xls_mlist)):
    fig, ax = plt.subplots(figsize=(12,4))
    cmap = color = plt.cm.Oranges(np.linspace(0.5, 0.95, len(data_mlist[i])))
    (np.linspace(0.5, 0.85, len(data_mlist[i])))
    for j in range(len(data_mlist[i])):
        df = data_mlist[i][j]

        timecolumns = df[:,2]
        NOM_MOD = df[:,6]
        tempval = str(int(np.round(df[0][3])))
        # mask = (NOM_MOD >= 0) & (NOM_MOD <=1)

        ax.semilogx(timecolumns, NOM_MOD, linewidth = '2', label = tempval + ' °C', color = cmap[j])
        ax.legend()

    ax.set_title(F_Name[i] + ' Stress Relaxation Curves')
    ax.set_ylim(0,1)
    ax.set_xlim(left=1)
    ax.set_xlabel('Time (s)')
    ax.set_ylabel('Normalized Shear Modulus $G(t)/G(0)$')
    fig.tight_layout()
    # fig.savefig(F_Name[i] + ' Stress Relaxation Curves', dpi=300, bbox_inches="tight")

plt.show()


