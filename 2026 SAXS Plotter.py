import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import pathlib as pth
import os
from scipy.signal import lfilter

directoryPath = os.path.abspath(os.path.dirname(__file__)) # Detect current directory
os.chdir(directoryPath) # Change working directory to current directory

dat_mlist = [] # List of lists of dat data
F_Name = [] # List of file names
delimiter = "################################################################################" # mark in .dat file that transitions from beam/file properties to data output

# Identify and store all dat in the directory
for root,dirs,files in os.walk(directoryPath):
    for file in files:
       if file.endswith(".dat"):
           Data=pth.Path(file)
           delimcount = 0
           start_row = None 
           F_Name.append(file.split(".")[0])
           with open(Data, "r") as f:
               for i, line in enumerate(f):
                   if delimiter in line: 
                       delimcount += 1
                       if delimcount == 2: 
                           start_row = i + 1
                           break
           Vals = pd.read_csv(Data,skiprows=start_row, header=0, sep=r"\s+")
           dat_mlist.append(Vals)


# Extract data into floats... regardless of data type
Q_LIST, I_LIST, SIG_LIST = [], [], []

for df in dat_mlist:
    cols = {c.lower().replace(" ", ""): c for c in df.columns}

    q_col = next(c for c in cols if c.startswith("q"))
    i_col = next(c for c in cols if c.startswith("i"))
    sig_col = next(c for c in cols if "sig" in c)

    Q_LIST.append(df[cols[q_col]].to_numpy())
    I_LIST.append(df[cols[i_col]].to_numpy())
    SIG_LIST.append(df[cols[sig_col]].to_numpy())

# Domain spacing calculation function
def tick_function(X):
    D_SPACING = 2*np.pi/(X*10)
    return ["%.3f" % z for z in D_SPACING]
Q_VAL2D_SPACING = np.linspace(0.01, 0.12, 8)

# Masking small data
Q_MASKED = []
I_MASKED = []

for q, I in zip(Q_LIST, I_LIST):
    mask = (q >= 0.01) & (q <= 0.12)
    Q_MASKED.append(q[mask])
    I_MASKED.append(I[mask])

# Normalizing intensity 
# I_MASKED_NORM = []
# for i in I_MASKED:
#     I_norm = i/np.nanmax(i)
#     I_MASKED_NORM.append(I_norm)

vert = 10000
sample_levels = {}
SampleIDName = []
next_level = 0
fig = plt.figure(figsize=(5.5,8), constrained_layout = True)
ax1 = fig.add_subplot(111)
ax2 = ax1.twiny()

best_label = {}

for i in range(len(I_LIST)):
    SampleID = F_Name[i].rsplit("_", 1)[0]
    SampleIDName.append(SampleID)
    if SampleID not in sample_levels:
        sample_levels[SampleID] = next_level
        next_level += 1

        
    level = sample_levels[SampleID] 
# Choose linestyle
    if F_Name[i].endswith("ETCHED"):
        ls = "--"
    elif F_Name[i].endswith("ASCAST"):
        ls = "-"
    else:
        ls = "-"
    ax1.semilogy(Q_MASKED[i], I_MASKED[i]*vert**level, color = 'k', linewidth = 2, linestyle = ls)
   # Making text labels
    x_end = Q_MASKED[i][-1]
    y_end = np.mean(I_MASKED[i][-20:]*vert**level) #Use last 20 points to account for final point tips thingythingy. 

    if SampleID not in best_label or y_end > best_label[SampleID][0]:
        best_label[SampleID] = (x_end, y_end)


for SampleIDName, (x_text, y_text) in best_label.items():
    ax1.text(x_text*0.83, y_text*3, SampleIDName)


ax1.set_xticks(Q_VAL2D_SPACING)
ax1.set_xlabel('Scattering Vector Q ($\u212B^{-1})$')
ax1.set_yticks([])
ax1.set_ylabel('Intensity (Arb. Units)')
ax2.set_xlim(ax1.get_xlim())
ax2.set_xticks(Q_VAL2D_SPACING)
ax2.set_xlabel('Domain Spacing (nm)')
ax2.set_xticklabels(tick_function(Q_VAL2D_SPACING))
plt.suptitle('SAXS Spectra', fontsize = '16')

plt.show()
