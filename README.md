# Geospatial Road Network Analysis
Which road segments have the most simulated incidents within 50 metres?

Select **Code → Download ZIP** and extract the entire archive. Open Roads.qgz in QGIS 3.40 or later. Keep the four GeoPackage files beside it. Orange points match a road and grey points fall outside the threshold. Darker, thicker lines indicate more matches. Open the road attribute table and sort event_count descending.

## Results
12 fictional roads and 120 simulated points. 64 points matched, 56 remained unassigned. Roads 3 and 4 tied at 9 each. These are synthetic counts and cannot establish actual road risk. No employer data is included.

## Reproduce on Windows
Close the QGIS project first. In the extracted folder, use Python 3.12 with these commands.

    py -3.12 -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt
    .venv\Scripts\python analyze.py

The script reads *.geojson and regenerates the GeoPackages and CSV files. Use --sample only to overwrite the input files with the original seeded example. The analysis uses a local UTM projection (EPSG 32644), clips to the study area and joins points to 50 m buffers. It keeps the nearest road per event and uses the lower ID for equal distances. Distances are straight-line metres. Check matches.csv for individual assignments and ranking.csv for totals.

## Optional PostgreSQL / PostGIS comparison
Use a fresh practice database with the postgis extension enabled. From a GDAL shell in this folder, substitute your database connection settings. Each command creates a new table.

    ogr2ogr -f PostgreSQL "PG:dbname=gis_demo" roads.geojson -nln roads -lco GEOMETRY_NAME=geom
    ogr2ogr -f PostgreSQL "PG:dbname=gis_demo" incidents.geojson -nln incidents -lco GEOMETRY_NAME=geom
    ogr2ogr -f PostgreSQL "PG:dbname=gis_demo" boundary.geojson -nln boundary -lco GEOMETRY_NAME=geom

Open road.sql in pgAdmin and run it in this database. Compare the counts with ranking.csv and the individual rows in demo_matches with matches.csv. The SQL is provided for practice and has not been tested on a live database.
