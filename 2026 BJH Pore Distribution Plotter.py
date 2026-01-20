import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import pathlib as pth
from scipy.optimize import curve_fit
import os

directoryPath = os.path.abspath(os.path.dirname(__file__)) # Detect current directory
os.chdir(directoryPath) # Change working directory to current directory

csv_mlist = [] # List of lists of dat data
columns_nm = ['Radius', 'Pore Volume', 'Pore Surf Area','dV(r)','dS(r)']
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

RADIUS_LIST, POREVOL_LIST, PORESA_LIST, DRDIST_LIST = [], [], [], []

for df in csv_mlist:
    cols = {c.lower().replace(" ", ""): c for c in df.columns}
    r_col = next(c for c in cols if c.startswith("rad"))
    pv_col = next(c for c in cols if c.startswith("porev"))
    ps_col = next(c for c in cols if c.startswith("pores"))
    dr_col = next(c for c in cols if c.startswith("dv(r)"))

    RADIUS_LIST.append(df[cols[r_col]].to_numpy())
    POREVOL_LIST.append(df[cols[pv_col]].to_numpy())
    PORESA_LIST.append(df[cols[ps_col]].to_numpy())
    DRDIST_LIST.append(df[cols[dr_col]].to_numpy())

for i in range(len(RADIUS_LIST)):
    RADIUS_LIST[i] = RADIUS_LIST[i]/10 # Convert from Angstrom to nm
    DRDIST_LIST[i] = DRDIST_LIST[i]/10 # Convert from Angstrom to nm


# Define a Voigt function
def Voigt(x, ampG1, cenG1, sigmaG1, ampL1, cenL1, widL1):
    return (ampG1*(1/(sigmaG1*(np.sqrt(2*np.pi))))*(np.exp(-((x-cenG1)**2)/(2*sigmaG1**2)))) +\
              ((ampL1*widL1**2/((x-cenL1)**2+widL1**2)) )

FITOUTPUT_LIST = []
radii_range = np.linspace(0,20,500)

for i in range(len(RADIUS_LIST)):
    amp = np.max(DRDIST_LIST[i])
    center = RADIUS_LIST[i][np.argmax(DRDIST_LIST[i])]
    
    imax = np.argmax(DRDIST_LIST[i])
    half = 0.5 * amp
    left_idx = np.where(DRDIST_LIST[i][:imax] <= half)[0]
    right_idx = np.where(DRDIST_LIST[i][imax:] <= half)[0]

    if len(left_idx) == 0 or len(right_idx) == 0:
        width = (RADIUS_LIST[i].max() - RADIUS_LIST[i].min()) * 0.1  # fallback guess
    else:
        iL = left_idx[-1]
        iR = imax + right_idx[0]
        fwhm = RADIUS_LIST[i][iR] - RADIUS_LIST[i][iL]
        width = fwhm / 2.355

    Ini_G = [amp, center, width, 0.8*amp, center, width]
    try: 
        popt, pcov = curve_fit(Voigt, RADIUS_LIST[i], DRDIST_LIST[i], p0=Ini_G, maxfev = 20000)
        FITOUTPUT_LIST.append(Voigt(radii_range, *popt))
    except RuntimeError:
        fit_curve = np.full_like(radii_range, np.nan)
        popt = np.full(len(Ini_G), np.nan)
        FITOUTPUT_LIST.append(fit_curve)

# Plot results    
subpltcnt = len(RADIUS_LIST)
if subpltcnt > 4:
    rowcount = 4
else:
    rowcount = subpltcnt
    
columncount = int(np.ceil(subpltcnt/4))
fig, axes = plt.subplots(nrows = rowcount, ncols = columncount, figsize=(12,6*columncount), sharex = True, tight_layout = True, squeeze=False)
axes = np.atleast_1d(axes)

for i in range(len(RADIUS_LIST)):

    row = i % 4
    col = i // 4

    ax = axes[row, col]

    ax.plot(radii_range, FITOUTPUT_LIST[i], linewidth = '1', color = 'b', alpha = 0.5)
    ax.plot(RADIUS_LIST[i], DRDIST_LIST[i], linestyle = 'None', linewidth = '2', color = 'b', marker = 'o', markersize = '4')
    ax.vlines(RADIUS_LIST[i][np.argmax(DRDIST_LIST[i])],0, np.array(ax.get_ylim()[1]), alpha = 0.5, linewidth = 0.5)
    ax.set_xlim(0,15)

    Volume_Val = np.array2string(np.round(POREVOL_LIST[i][-1],3))
    text_array1 = 'Pore Volume: ' + Volume_Val + ' $cm^3$/g'
    SA_Val = np.array2string(np.round(PORESA_LIST[i][-1],3))
    text_array2 = 'Pore Surface Area: ' + SA_Val + ' $m^2$/g'

    ax.text(0.95, 0.95, text_array1,transform=ax.transAxes,fontsize=12,verticalalignment='top', horizontalalignment='right', 
                  bbox=dict(boxstyle="round,pad=0.3", edgecolor='black', facecolor='lightgray'))
    ax.text(0.95, 0.79, text_array2,transform=ax.transAxes,fontsize=12,verticalalignment='top', horizontalalignment='right', 
        bbox=dict(boxstyle="round,pad=0.3", edgecolor='black', facecolor='lightgray'))
    
    mol, crosslink = F_Name[i].split("-")
    subplt_title = f"{mol.replace('%','')} mol% {crosslink}"
    ax.set_title(subplt_title, fontsize = 10)

# hide unused subplots
for j in range(subpltcnt, len(axes)):
    axes[j].set_visible(False)

fig.supxlabel('Pore Radius (nm)')
fig.supylabel('Differential Pore Size ($cm^3$ $g^{-1}$ $nm^{-1}$)')
if len(RADIUS_LIST) == 1:
    fig.suptitle('BJH Pore Size Distribution Plot ', fontsize = 12)
else: 
    fig.suptitle('BJH Pore Size Distribution Plots', fontsize = 12)

plt.show()

