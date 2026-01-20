### Want script to read csvs within a folder, break them down into digestible lists and plot the results in a nice manner
import time
time0 = time.time()
# Importing everything that would be needed
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import pathlib as pth
from scipy.signal import lfilter
import os

directoryPath = os.path.abspath(os.path.dirname(__file__)) # Detect current directory
os.chdir(directoryPath) # Change working directory to current directory

csv_mlist = [] # List of lists of csv data
F_Name = [] # List of file names
Col_Names = ['Time', 'Temperature', 'Mass']
delimiter = "StartOfData" # mark in .txt file that transitions from run properties to run data

# Identify and store all csvs in the directory
for root,dirs,files in os.walk(directoryPath):
    for file in files:
       if file.endswith(".txt"):
           Data=pth.Path(file)
           delimcount = 0
           start_row = None 
           F_Name.append(file.split(".")[0])
           with open(Data, "r", encoding="utf-16") as f:
               for i, line in enumerate(f):
                   if delimiter in line: 
                       delimcount += 1
                       if delimcount == 1: 
                           start_row = i + 1
                           break
           Vals = pd.read_csv(Data,skiprows=start_row, header=None, sep=r"\s+", encoding="utf-16", names = Col_Names)
           csv_mlist.append(Vals)

#Extract data
TIME_LIST, TEMP_LIST, MASS_LIST = [], [], []

for df in csv_mlist:
   TIME_LIST.append(df['Time'].to_numpy())
   TEMP_LIST.append(df['Temperature'].to_numpy())
   MASS_LIST.append(df['Mass'].to_numpy())

# Now we want to find the initial mass for all 
INIT_MASS = []

for i in range(len(MASS_LIST)):
    INIT_MASS.append(MASS_LIST[i][0])

# Now we want to find the points in whjich the weight of the sample is 95%, 50% and 5% of the original weight
w95 = []
w50 = []
w05 = []
for i in range(len(MASS_LIST)):
    iter = i
    w95Met = False
    w50Met = False
    w05Met = False
    for j in range(len(MASS_LIST[i])):
        if MASS_LIST[i][j] < 0.95 * INIT_MASS[iter] and w95Met == False:
            w95.append(j)
            w95Met = True
        if MASS_LIST[i][j] < 0.50 * INIT_MASS[iter] and w50Met == False:
            w50.append(j)
            w50Met = True
        if MASS_LIST[i][j] < 0.05 * INIT_MASS[iter] and w05Met == False:
            w05.append(j)
            w05Met = True
    if w05Met == False:
        w05.append('None')

# Normalize mass on each run
for i in range(len(MASS_LIST)):
    MASS_LIST[i] = MASS_LIST[i]/INIT_MASS[i]

# Now we plot
fig, ax1 = plt.subplots(figsize=(12,7), constrained_layout = True)

for i in range(len(MASS_LIST)):
    SampleID = F_Name[i].rsplit("_", 1)[0]
   # Choose linestyle
    if F_Name[i].endswith("ETCHED"):
        ls = "--"
    elif F_Name[i].endswith("ASCAST"):
        ls = "-"
    else:
        ls = "-"
    
    pts = [w95[i], w50[i], w05[i]]
    line, = ax1.plot(TEMP_LIST[i], MASS_LIST[i], linestyle = ls, linewidth = 2, label = SampleID)
    line_color = line.get_color()
    ax1.plot(TEMP_LIST[i][pts], MASS_LIST[i][pts], 'o', color = line_color)
    ax1.set_xlim(right=TEMP_LIST[i][-10])

ax1.set_xlabel('Temperature (°C)', fontsize = '12')
ax1.set_ylabel('Mass %', fontsize = '12')
ax1.legend()
plt.title('Thermogravimetric Analysis', fontsize = '16')
plt.show()

