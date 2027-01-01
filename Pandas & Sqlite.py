import json
import pandas as pd
from pathlib import Path
import numpy as np
import sqlite3 as s3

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
# print(plz_sh_filtered[plz_sh_filtered["Postleitzahl"] == "24941"])

# Aggregate to one reference point per postal code (mean of all localities).
# plz_sh_filtered keeps the individual localities for the optional place selection.
plz_mittel = plz_sh_filtered.groupby("Postleitzahl", as_index=False)[["Breitengrad", "Längengrad"]].mean()
print(plz_mittel.shape)


#print(saeulen_sh.columns.tolist())


# Select targets (saeulen_sh)
saeulen_sh_filtered = saeulen_sh[[
    "Ladeeinrichtungs-ID", "Betreiber", "Anzeigename (Karte)", "Status",
    "Art der Ladeeinrichtung", "Anzahl Ladepunkte", "Nennleistung Ladeeinrichtung [kW]",
    "Straße", "Hausnummer", "Adresszusatz", "Postleitzahl", "Ort", "Breitengrad", "Längengrad",
    "Standortbezeichnung", "Informationen zum Parkraum", "Bezahlsysteme",
    "Öffnungszeiten"
]]
print(saeulen_sh_filtered.shape)

# Keep only stations in operation (emergency view: all charging speeds)
saeulen_alle = saeulen_sh_filtered[saeulen_sh_filtered["Status"] == "In Betrieb"]
print(saeulen_alle.shape)

# Build display name and full address. Operator as fallback
saeulen_alle["Name"] = saeulen_alle["Anzeigename (Karte)"].fillna(saeulen_alle["Betreiber"]).str.strip()

## Within the SQlite Check: PLZ showed typos. 
### Correct five postal codes that do not exist (typos, checked against neighbouring stations)
plz_korrektur = {
    "02355": "23558",
    "22541": "25541",
    "25839": "25938",
    "24748": "24784",
    "24540": "24537"
}
saeulen_alle["Postleitzahl"] = saeulen_alle["Postleitzahl"].replace(plz_korrektur)

saeulen_alle["Adresse"] = saeulen_alle["Straße"] + " " + saeulen_alle["Hausnummer"] + ", " + saeulen_alle["Postleitzahl"] + " " + saeulen_alle["Ort"]

# Default view: fast charging only, min. 50 kW (max. 20-25 minutes between two visits)
saeulen_schnell = saeulen_alle[(saeulen_alle["Art der Ladeeinrichtung"] == "Schnellladeeinrichtung") & (saeulen_alle["Nennleistung Ladeeinrichtung [kW]"] >= 50)]
print(saeulen_schnell.shape)

# NumPy test
# print(np.sqrt(25))

# Straight-line distance in km
# For a small area like Schleswig-Holstein, Pythagoras is sufficient.
# For all of Germany, I would use the Haversine formula, because 65 km per degree of longitude is not accurate everywhere.

# Distance in km (Pythagoras, flat approximation for Schleswig-Holstein)
def entfernung_km(breite1, laenge1, breite2, laenge2):
    nord_sued = (breite2 - breite1) * 111
    ost_west = (laenge2 - laenge1) * 65
    return np.sqrt(nord_sued ** 2 + ost_west ** 2)


# Test
# print("Hamburg bis Lübeck in Km:")
# print(entfernung_km(53.5511, 9.9937, 53.8655, 10.6866))


# Nearest stations for a single postal code
start = plz_mittel[plz_mittel["Postleitzahl"] == "24943"].iloc[0]
print(start)

km = entfernung_km(start["Breitengrad"], start["Längengrad"], saeulen_schnell["Breitengrad"], saeulen_schnell["Längengrad"])
print(len(km))

next_opt = saeulen_schnell.assign(km=km).drop_duplicates(subset=["Straße", "Hausnummer", "Ort"]).nsmallest(3, "km")
print(next_opt[["Betreiber", "Straße", "Hausnummer", "Ort", "km"]].to_string())

# Nearest stations for all postal codes
def naechste_drei(saeulen):
    ergebnis = {}
    for zeile in plz_mittel.itertuples():
        km = entfernung_km(zeile.Breitengrad, zeile.Längengrad, saeulen["Breitengrad"], saeulen["Längengrad"])
        next_opt = saeulen.assign(km=km).drop_duplicates(subset=["Straße", "Hausnummer", "Ort"]).nsmallest(3, "km")
        liste = []
        for saeule in next_opt.itertuples():
            liste.append({"name": saeule.Name, "adresse": saeule.Adresse, "km": f"{saeule.km:.1f}".replace(".", ",")})
        ergebnis[zeile.Postleitzahl] = liste
    return ergebnis

ergebnis = naechste_drei(saeulen_schnell)
ergebnis_notfall = naechste_drei(saeulen_alle)

print(len(ergebnis))

# Export for the website (works offline)
inhalt = "const plz_index = " + json.dumps(ergebnis, ensure_ascii=False, indent=2) + ";"
inhalt = inhalt + "\nconst plz_notfall = " + json.dumps(ergebnis_notfall, ensure_ascii=False, indent=2) + ";"
(Path(__file__).parent / "daten.js").write_text(inhalt, encoding="utf-8")
print(ergebnis["24943"])



##--------------------------------------------------------------------------------------------------------------------------------------------------##
 #                                                            SQlite Check with test                                                                #
##--------------------------------------------------------------------------------------------------------------------------------------------------##


verbindung = s3.connect(ordner / "ladefinder.db")
saeulen_schnell.to_sql("saeulen_schnell", verbindung, if_exists="replace", index=False)
saeulen_alle.to_sql("saeulen_alle", verbindung, if_exists="replace", index=False)
plz_mittel.to_sql("plz_mittel", verbindung, if_exists="replace", index=False)


top10 = """
SELECT  Ort, 
        Count(*) AS Anzahl
FROM saeulen_schnell
GROUP BY 
    Ort
ORDER BY 
    Anzahl DESC
LIMIT 
    10
;
"""

LE_ID_multiused = """
SELECT  "Ladeeinrichtungs-ID" AS LE_ID, 
        COUNT(*) AS Anzahl
FROM saeulen_alle

GROUP BY 
    LE_ID
HAVING 
    COUNT(LE_ID) > 1
ORDER BY 
    COUNT(LE_ID) DESC
;"""

#LE_ID_Duplicates_Check = """  
#SELECT * FROM saeulen_alle WHERE "Ladeeinrichtungs-ID" = 1172003"""

PLZ_NULLS = """
SELECT  sa."Ladeeinrichtungs-ID", 
        sa.Straße, 
        sa.Postleitzahl, 
        sa.Ort                  
FROM saeulen_alle sa

LEFT JOIN 
    plz_mittel pm 
ON 
    pm."Postleitzahl" = sa."Postleitzahl"
WHERE 
    pm.Postleitzahl IS NULL
;"""

for i in range(4):
    print("")
print("Die 10 Orte mit den meisten Target-Ladestationen:")
print("")
print(pd.read_sql(top10, verbindung))
print("")
print("Ladeeinrichtungs_IDs - welche mehrfach verwendet werden")
print(pd.read_sql(LE_ID_multiused, verbindung))
print("")
#print(pd.read_sql(LE_ID_Duplicates_Check, verbindung))
print("Welche Säulen haben Postleitzahlen, die in plz_mittel fehlen? Oder korrigiert? (Dann: Empty DataFrame!)")
print(pd.read_sql(PLZ_NULLS, verbindung))

verbindung.close()