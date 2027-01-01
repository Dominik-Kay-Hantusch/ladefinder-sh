# Ladefinder SH

**Das Telefon klingelt, ein E-Auto muss laden: Wo sind die drei nächsten Ladesäulen?**

Für etwas Kontext wurde aus diesem Projekt für mich eine besondere Fallstudie mit erfundener Kundin, gespielt von einer KI. Die Ladesäulen sind echt.

## Ausprobieren

Repository über **Code → Download ZIP** herunterladen, entpacken, `index.html` doppelklicken. Installieren muss man nichts, Internet braucht man danach auch nicht mehr. Zum Testen passt zum Beispiel die `24943`, das ist Flensburg.

## So sieht die Seite aus

In beiden Bildern läuft dieselbe Suche nach `24943`, links am PC und rechts in Handybreite.

**Wegweiser:** So startet die Seite. Die Farben kennt man von der Straße: Blau bringt schnell ans Ziel, Gelb dauert länger.

![Wegweiser: blaue Tafel mit den drei nächsten Schnellladern für die Postleitzahl 24943, links am PC, rechts in Handybreite](screenshots/wegweiser.png)

Ganz unten auf der Seite steckt unter „Darstellung“ noch eine schlichte Fassung mit Textmarker. Dieser Wechsel zur minimalistischen Darstellung war mir wichtig, damit zum Beispiel Leute mit ADHS den Fokus besser behalten können. Bei einem echten Unternehmen würde ich die Ansicht passend zum Kunden auswählen, je nachdem, wie es strukturiert ist, wofür es steht und wie es bisher arbeitet: entweder minimalistisch, damit man sich einfacher konzentrieren kann, oder thematisch passend ausgestaltet, damit sich der Kunde schnell mit der Seite anfreundet und Spannung und Angst abbaut.

**Textmarker:** Schwarz auf Weiß, ohne Drumherum. Markiert ist immer, was als Nächstes am Telefon gesagt wird.

![Textmarker: dieselben drei Treffer auf weißem Grund, die Adressen gelb markiert, links am PC, rechts in Handybreite](screenshots/textmarker.png)

[So sah die Seite vorher aus](screenshots/suche_vorher.png)

## Der Auftrag in fünf Sätzen

Das Tool ist für eine Person, die mit Technik wenig am Hut hat und an einem festen Arbeitsplatz im Büro sitzt. Gebraucht wird es, wenn das Telefon klingelt, ein E-Auto laden muss und schnell klar sein soll, wo das geht. Eingegeben wird die Postleitzahl, heraus kommen die drei nächsten Ladesäulen mit Adresse. Das Ganze soll unkompliziert sein, zuverlässig auch ohne Internet laufen und die Daten auf Knopfdruck zeigen. Ob eine Säule gerade besetzt ist, kann es nicht sagen.

## Wie es dazu kam

Ich bin Fan von erneuerbaren Energien und wollte endlich mein erstes eigenes JavaScript schreiben. Damit ich nicht einfach drauflosbaue, habe ich mir eine Kundin dazugeholt: Maren leitet das Büro eines lokalen, kleinen Pflegedienstes, der gerade die ersten zwei Autos auf Strom umstellt. Gespielt hat sie eine KI. Den Auftrag musste ich im Gespräch trotzdem selbst herausfinden.

Am meisten verändert hat das Projekt eine Zahl: Zwischen zwei Besuchen sind höchstens 20 bis 25 Minuten Zeit. Die nächste Säule hilft also wenig, wenn das Auto dort stundenlang steht. Deshalb zeigt die Seite zuerst nur Schnelllader ab 50 kW. Alle anderen Säulen gibt es über den Notfall-Knopf, mit einer deutlichen Warnung dazu.

## Vom Register auf die Seite

**120.230 Einträge in ganz Deutschland → 4.547 in Schleswig-Holstein → 4.546 in Betrieb → 1.347 Schnelllader ab 50 kW**

1. **Python (pandas)** liest das Ladesäulenregister und die Postleitzahlen ein, filtert und rechnet für jede der 517 Postleitzahlen die drei nächsten Säulen aus.
2. **SQL (SQLite)** prüft, ob die Daten zusammenpassen.
3. **Die Seite** rechnet nichts mehr, sie schlägt nur noch nach. Darum ist sie sofort da und läuft ohne Internet.

Für die Entfernung reicht mir hier der gute alte Pythagoras, denn Schleswig-Holstein ist klein genug. Für ganz Deutschland würde ich die Haversine-Formel nehmen, weil ein Längengrad nicht überall gleich viele Kilometer breit ist.

## Was mir in den Daten aufgefallen ist

Beim Prüfen mit SQL blieben fünf Säulen übrig, deren Postleitzahl es in Schleswig-Holstein gar nicht gibt. Aus `23558` war zum Beispiel `02355` geworden. Ich habe sie mit den Säulen in der Nachbarschaft verglichen und in Python von Hand korrigiert. Die Korrekturen stehen offen im Code, damit man sie nachvollziehen kann. Der KI waren diese fünf schon aus einer Vorprüfung bekannt.

Bei deutlich mehr Fällen hätte ich das nicht von Hand gemacht, sondern mittels einer zusätzlichen Liste aller Orte und ihrer Postleitzahlen abgeglichen.

## Was der Ladefinder nicht kann

- **Besetzt oder frei?** Das steht nicht im Register.
- **Fahrstrecke:** Die Kilometer sind Luftlinie ab der Mitte der Postleitzahl. Mit dem Auto ist es weiter.
- **Über die Landesgrenze schauen:** Säulen in Hamburg, Niedersachsen, Mecklenburg-Vorpommern oder Dänemark fehlen, auch wenn sie näher wären.
- **Aktuell bleiben:** Die Daten sind vom 08.12.2026 und ändern sich nicht von allein.
- **Überall die richtige Mitte treffen:** Bei mindestens sechs Postleitzahlen liegt der Mittelpunkt von GeoNames falsch, zum Beispiel bei `23570` in Travemünde. Dort zeigt die Seite Säulen aus der Lübecker Innenstadt.

## Was von mir ist und was von der KI

**Von mir:** das Gespräch mit Maren und alle Entscheidungen daraus, die Suche in JavaScript, die Datenaufbereitung in Python und die SQL-Abfragen. Auch die Frage, ob jemand über das Eingabefeld Code einschleusen könnte, kam von mir. Per XSS geht das nicht. Die Seite zeigt alles nur als Text an.

**Von der KI (Claude):** die GUI-Gestaltung aus dem minimalistischen Grundgerüst heraus in zwei Darstellungen (ausgesucht habe ich sie), Anpassungen für Tastatur und Screenreader, Vorschläge für die Texte auf der Seite (freigegeben von mir), die Ausgabe als Liste, der Filter auf Schleswig-Holstein, die Abfrage für falsche Postleitzahlen vorgeschlagen (ich habe sie angepasst), der Notfall-Schalter und die Enter-Taste (von mir in Auftrag gegeben), die Ordnerpfade und der Export nach `daten.js`.

**Geprüft am 01.01.2027:** Claude hat alle 517 Postleitzahlen mit und ohne Notfall-Knopf automatisch durchklicken lassen, in beiden Darstellungen, in Chromium und Firefox, ohne Internet. Jede zeigte die drei Säulen, die in den Daten stehen. Ich habe die Seite außerdem selbst als Testperson geprüft: mit dem Handy, mit Safari und mit dem Windows-Laptop.

## Womit ich weitermachen möchte

- echte Fahrstrecken statt Luftlinie: einmal vorab berechnet, damit die Seite offline bleibt, und dazu ein Onlinemodus zum Einschalten, der die tatsächlichen Kilometer über eine API abfragt
- eine kleine Karte zu den Treffern
- eine Sync-Funktion, die man bei Onlineverbindung selbst auslöst
- automatische Tests, die direkt im Projekt liegen

## Selbst neu berechnen

Nur nötig, wenn du neuere Daten einsetzen willst. Du brauchst Python mit pandas (`pip install pandas`) und einen Ordner `GitHub_Ignore` neben dem Skript, mit diesen beiden Dateien:

- `Ladesaeulenregister_BNetzA_2026-12-08.csv` aus dem [Ladesäulenregister der Bundesnetzagentur](https://data.bundesnetzagentur.de/Bundesnetzagentur/DE/Fachthemen/ElektrizitaetundGas/E-Mobilitaet/Ladesaeulenregister_BNetzA_2026-12-08.csv)
- `DE.txt` aus der `DE.zip` von [GeoNames](https://download.geonames.org/export/zip/)

Dann `python "Pandas & Sqlite.py"` starten. Das Skript schreibt `daten.js` neu. Bei einer neueren Registerdatei musst du den Dateinamen im Skript anpassen.

## Quellen

Ladesäulenregister der Bundesnetzagentur (Stand 08.12.2026) und Postleitzahlen von GeoNames, beide [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.de), von mir bearbeitet.

Moin und danke, dass du bis hierhin gelesen hast! 🌴
