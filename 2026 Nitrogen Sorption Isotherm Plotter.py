import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import pathlib as pth
import os

directoryPath = os.path.abspath(os.path.dirname(__file__)) # Detect current directory
os.chdir(directoryPath) # Change working directory to current directory

csv_mlist = [] # List of lists of dat data
columns_nm = ['Relative Pressure', 'Volume @ STP']
F_Name = [] # List of file names

# Identify and store all .csv in the directory
for root,dirs,files in os.walk(directoryPath):
    for file in files:
       if file.endswith(".csv"):
           Data=pth.Path(file)
           F_Name.append(file.split(".")[0])
           Vals = pd.read_csv(Data, usecols = columns_nm)
           csv_mlist.append(Vals)

# Convert to arrays

P_LIST, VOL_LIST = [], []

for df in csv_mlist:
    cols = {c.lower().replace(" ", ""): c for c in df.columns}
    p_col = next(c for c in cols if c.startswith("relative"))
    vol_col = next(c for c in cols if c.startswith("volume"))

    P_LIST.append(df[cols[p_col]].to_numpy())
    VOL_LIST.append(df[cols[vol_col]].to_numpy())

max_index = []
for i in range(len(P_LIST)):
    max_index.append(np.argmax(P_LIST[i]))

# Plot results    
subpltcnt = len(P_LIST)
fig, axes = plt.subplots(nrows = subpltcnt, ncols = 1, figsize=(8,4*subpltcnt*0.9), sharex = True, tight_layout = True)
axes = np.atleast_1d(axes)

for i in range(len(P_LIST)):
    axes[i].plot(P_LIST[i][i:max_index[i]+1], VOL_LIST[i][i:max_index[i]+1], linewidth = '2', color = 'r', marker = 'o', markersize = '4')
    axes[i].plot(P_LIST[i][max_index[i]:], VOL_LIST[i][max_index[i]:], linewidth = '2', color = 'b', marker = 'o', markersize = '4')
    mol, crosslink = F_Name[i].split("-")
    subplt_title = f"{mol.replace('%','')} mol% {crosslink}"
    axes[i].set_title(subplt_title, fontsize = 10)

fig.legend(['Adsorption', 'Desorption'])
if len(P_LIST) == 1:
    fig.suptitle('Nitrogen Sorption Isotherms', fontsize = 16)
else: 
    fig.suptitle('Nitrogen Sorption Isotherms', fontsize = 16)
fig.supxlabel('Relative Pressure, P/P$_o$', fontsize=12)
fig.supylabel('Volume @ STP (cm$^3$/g)', fontsize = 12)

plt.show()