# BA_Walddynamik_Harz

Skripte zur Analyse der Walddynamik im Westharz.

## Über dieses Repository

Dieses Repository ist Teil einer Bachelorarbeit zum Thema **"Walddynamiken im Westharz"**.

| | |
|---|---|
| **Studentin** | Cara Haase |
| **Hochschule** | Leibniz Universität Hannover |
| **Institut** | Institut für Erdsystemwissenschaften |
| **Abteilung** | Physische Geographie |
| **Datum** | 04.06.2026 |

Die Skripte verarbeiten Fernerkundungsdaten (Sentinel-2-Multispektraldaten) zur
Untersuchung der Walddynamik. Sie umfassen die Extraktion spektraler Signaturen
einzelner Baumarten, die Berechnung verschiedener Vegetations- und Feuchteindizes,
die Ableitung statistischer Kennwerte je Untersuchungsgebiet sowie die Berechnung
von Diversitätsindizes.

## Voraussetzungen

**Voraussetzung ist eine Installation von [ArcGIS Pro](https://www.esri.com/de-de/arcgis/products/arcgis-pro/).**
Die Skripte werden innerhalb von ArcGIS Pro ausgeführt (z. B. über das integrierte
Python-Fenster, die ArcGIS-Notebooks oder die mitgelieferte Python-Umgebung).
Sie nutzen die ArcGIS-eigene Python-Bibliothek **`arcpy`** sowie die Erweiterung
*Spatial Analyst / Image Analyst* und können daher nicht ohne ArcGIS Pro ausgeführt
werden.

**SQL-Datenbank aus [Sentinel-2 machine learning dataset for tree species classification in Germany](https://www.openagrar.de/receive/openagrar_mods_00094435):**
Außerdem muss der folgende SQL-Datensatz herruntergeladen, entpackt und an einem lesbaren Ort im System abgelegt werden.


Verwendete Python-Pakete:

- `arcpy` (Teil von ArcGIS Pro)
- `pandas` (Export der Statistik nach Excel)
- `numpy` (Berechnung der Diversitätsindizes)
- `sqlite3`, `json`, `struct` (Standardbibliothek, für die spektrale Extraktion)

> **Hinweis:** Alle Pfade in den Skripten sind Platzhalter (`Path\to\...`) und müssen
> vor der Ausführung an die lokale Umgebung angepasst werden.

## Untersuchungsgebiet (AOI)

Das Untersuchungsgebiet liegt im Westharz und wird in
`SQL_Request_and_JSON.py` über folgende geografische Bounding Box (WGS84) eingegrenzt:

- Längengrad: **10,17° – 10,73° E**
- Breitengrad: **51,58° – 51,94° N**

## Skripte im Überblick

| Skript | Zweck |
|---|---|
| `SQL_Request_and_JSON.py` | Extraktion spektraler Signaturen je Baumart aus einer SQLite-Datenbank und Export als JSON-Endmember-Datei für ArcGIS |
| `NDVI.py` | Berechnung des Normalized Difference Vegetation Index |
| `NDMI.py` | Berechnung des Normalized Difference Moisture Index |
| `CIg.py` | Berechnung des Chlorophyll Index (green) |
| `StatistikIndizes.py` | Berechnung zonaler Statistiken aus den Indexrastern und Export nach Excel |
| `DiversitätsIndizes.py` | Berechnung der Simpson- und Shannon-Wiener-Diversitätsindizes |

### `SQL_Request_and_JSON.py`

Extrahiert spektrale Signaturen (Endmember) einzelner Baumarten aus einer
SQLite-Datenbank und exportiert sie als JSON-Datei, die anschließend für die
spektrale Klassifikation in ArcGIS (`ClassifyRasterUsingSpectra`) genutzt werden kann.

Ablauf:

- Verbindet sich mit der SQLite-Datenbank und filtert Datensätze nach räumlicher
  Bounding Box (AOI), zeitlichem Fenster (Day-of-Year je Monat) und Reinheit der
  Pixel (`is_pure = 1`, keine Störungsereignisse).
- Das Zeitfenster ist über Monatsbereiche (Jun–Sep) bzw. den Day-of-Year-Bereich
  konfigurierbar; zusätzlich wird nach einem Jahr gefiltert (Standard: 2019).
- Berücksichtigte Baumarten: Fichte (*Norway Spruce*), sonstige Fichten
  (*other Spruces*), Buche (*Beech*) und Robinie (*Black locust*).
- Entpackt die binären BOA-Reflexionswerte (10 Spektralbänder) und sammelt
  bis zu 6 Stichproben je Baumart.
- Schreibt eine Esri-Endmember-Definitionsdatei (JSON) mit den spektralen Profilen
  in der von ArcGIS erwarteten Bandreihenfolge (B02, B03, B04, B05, B06, B07, B08,
  B08A, B11, B12).

### `NDVI.py`

Berechnet für alle Raster im Workspace den **NDVI (Normalized Difference Vegetation
Index)** mittels `arcpy.sa.NDVI` (NIR-Band 8, Rot-Band 4) und speichert die
Ergebnisraster mit dem Präfix `NDVI_`.

### `NDMI.py`

Berechnet für alle Raster im Workspace den **NDMI (Normalized Difference Moisture
Index)** mittels `arcpy.sa.NDMI` (NIR-Band 8, SWIR1-Band 10) und speichert die
Ergebnisraster mit dem Präfix `NDMI_`.

### `CIg.py`

Berechnet für alle Raster im Workspace den **CIg (Chlorophyll Index green)** mittels
`arcpy.sa.CIg` (NIR-Band 8, Grün-Band 3) und speichert die Ergebnisraster mit dem
Präfix `CIg_`.

### `StatistikIndizes.py`

Leitet aus den (zugeschnittenen) Indexrastern zonale Statistiken je
Untersuchungszone ab und exportiert sie als Excel-Tabelle.

Ablauf:

- Listet alle Eingangsraster mit dem Präfix `Cliped_*` auf.
- Berechnet je Raster und Zone (`ZonalStatisticsAsTable`):
  - alle Standardkennwerte (MIN, MAX, MEAN, STD, MEDIAN),
  - das 75. Perzentil (PCT75),
  - das 25. Perzentil (PCT25).
- Führt die Kennwerte je Zone und Jahr zusammen und exportiert sie über `pandas`
  nach `Index_Statistic.xlsx`.

### `DiversitätsIndizes.py`

Berechnet Biodiversitäts-Kennwerte auf Basis von Ökosystemtyp-Rastern (EEA
ecosystem types) für definierte Untersuchungsgebiete (z. B. Nationalpark Harz,
Forstflächen).

Ablauf:

- Schneidet das Raster mit der jeweiligen AOI zu (`ExtractByMask`), wandelt es in ein
  NumPy-Array um und filtert NoData-Werte heraus.
- Berechnet den **Simpson-Index** (\(D = 1 - \sum \frac{c(c-1)}{N(N-1)}\)) und den
  **Shannon-Wiener-Index** (\(H = -\sum p_i \ln p_i\)).
- Gibt die Indizes je Untersuchungsgebiet aus.

## Verwendeter Workflow

1. **Spektrale Klassifikation vorbereiten** – `SQL_Request_and_JSON.py` erzeugt die
   Endmember-Datei der Baumarten für die spektrale Klassifikation in ArcGIS.
2. **Indizes berechnen** – `NDVI.py`, `NDMI.py` und `CIg.py` berechnen die
   Vegetations- und Feuchteindizes je Raster.
3. **Statistik ableiten** – `StatistikIndizes.py` aggregiert die Indizes zonal und
   exportiert die Kennwerte nach Excel.
4. **Diversität bewerten** – `DiversitätsIndizes.py` berechnet die Simpson- und
   Shannon-Wiener-Diversitätsindizes je Untersuchungsgebiet.

## Lizenz

Dieses Projekt steht unter der **MIT-Lizenz**. Die vollständigen Lizenzbedingungen
befinden sich in der Datei [`LICENSE`](LICENSE).

Copyright (c) 2026 lil0tree
