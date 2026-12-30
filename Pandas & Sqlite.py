import pandas as pd
from pathlib import Path

ordner = Path(__file__).parent / "GitHub_Ignore"

# Initial CSV loading sequence
ladesaeulen_csv = pd.read_csv(ordner / "Ladesaeulenregister_BNetzA_2026-12-08.csv", sep=";", skiprows=10, decimal=",", dtype={"Postleitzahl": str})
plz_csv = pd.read_csv(ordner / "DE.txt", sep="\t", header=None, dtype={1: str})

print(ladesaeulen_csv.shape)
print(plz_csv.shape)

# Filter for Schleswig-Holstein
print(ladesaeulen_csv["Bundesland"].value_counts())
saeulen_sh = ladesaeulen_csv[ladesaeulen_csv["Bundesland"] == "Schleswig-Holstein"]
plz_sh = plz_csv[plz_csv[3] == "Schleswig-Holstein"]

print(saeulen_sh.shape)
print(plz_sh.shape)

# Select, filter & name targets (plz_sh)
plz_sh_filtered = plz_sh[[1, 2, 9, 10]]
plz_sh_filtered.columns = ["Postleitzahl", "Ort", "Breitengrad", "Längengrad"]
print(plz_sh_filtered.shape)
print(plz_sh_filtered["Postleitzahl"].nunique())

# Check
#print(plz_sh_filtered[plz_sh_filtered["Postleitzahl"] == "24941"])

# Aggregate to one reference point per postal code (mean of all localities).
# plz_sh_filtered keeps the individual localities for the optional place selection.