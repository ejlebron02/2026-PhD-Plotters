### Want script to read csvs within a folder, break them down into digestible lists, and plot the results in a nice manner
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
csv_mlist = [] # List of lists of csv data
F_Name = [] # List of file names

# Identify and store all csvs in the directory
for root,dirs,files in os.walk(directoryPath):
    for file in files:
       if file.endswith(".csv"):
           Data=pth.Path(file)
           F_Name.append(file.split(".")[0])
           Vals = pd.read_csv(Data, index_col=False, names=['Wavelength', 'T%'], usecols=[0,1], skiprows = 2)
           csv_mlist.append(Vals)

T_LIST, WN_LIST = [], []

for df in csv_mlist:
    cols = {c.lower().replace(" ", ""): c for c in df.columns}
    t_col = next(c for c in cols if c.startswith("t"))
    wn_col = next(c for c in cols if c.startswith("wave"))

    T_LIST.append(df[cols[t_col]].to_numpy())
    WN_LIST.append(df[cols[wn_col]].to_numpy())

fig, ax1 = plt.subplots(figsize=(12,7), constrained_layout = True)
ax1ins = inset_axes(ax1, width="30%", height="30%", loc="lower left", bbox_to_anchor=(0.05, 0.05, 1, 1), bbox_transform=ax1.transAxes)
ax1ins.set_xlim(1780, 1700)

base = F_Name[0].split("_")[0]
mol, crosslink = base.split('-')
plt_title = f"{mol.replace('%','')} mol% {crosslink}"

for i in range(len(T_LIST)):
   # Choose linestyle
    if F_Name[i].endswith("ETCHED"):
        ls = "--"
    elif F_Name[i].endswith("ASCAST"):
        ls = "-"
    else:
        ls = "-"

    basecomp = F_Name[i].split("_")[0]
    if basecomp == base:
        ax1.plot(WN_LIST[i], T_LIST[i], linestyle = ls, linewidth = 2, color = 'k') 
        ax1ins.plot(WN_LIST[i], T_LIST[i], linestyle = ls, linewidth = 2, color = 'k')

ax1.invert_xaxis()


linestyles = []

# after plotting
for line in ax1.get_lines():
    linestyles.append(line.get_linestyle())
if '-' in linestyles and '--' in linestyles:
    legend_lines = [Line2D([0], [0], linestyle='-',  color='black', label='Unetched'),
        Line2D([0], [0], linestyle='--', color='black', label='Etched')]
    ax1.legend(handles=legend_lines, frameon=False)

ax1.set_xlabel('Wavenumber $cm^{-1}$', fontsize=15)
ax1.set_ylabel('Transmittance %', fontsize=15)
ax1.set_title(plt_title + ' FTIR Spectra')
ax1ins.set_title("C=O Region")

plt.show()

