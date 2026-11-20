import requests

import pandas as pd
import geopandas
import matplotlib.pyplot as plt
from geodatasets import get_path

url = "https://data.economie.gouv.fr/api/explore/v2.1/catalog/datasets/prix-des-carburants-en-france-flux-instantane-v2/records"
response = requests.get(url, params={"limit": 40}, timeout=15)
response.raise_for_status()

stations = response.json()["results"]

data_city = {
    "City": [],
    "Country": [],
    "Latitude": [],
    "Longitude": [],
}


for s in stations:
    print(s.get("ville"), "-", s.get("adresse"), "| Gazole:", s.get("gazole_prix"), "| Latitude:", s.get("geom")["lat"], "| Longitude:", s.get("geom")["lon"])
    data_city["City"].append(s.get("ville"))
    data_city["Country"].append("France")
    data_city["Latitude"].append(s.get("geom")["lat"])
    data_city["Longitude"].append(s.get("geom")["lon"])

print(data_city)

df = pd.DataFrame(data_city)

gdf = geopandas.GeoDataFrame(
    df, geometry=geopandas.points_from_xy(df.Longitude, df.Latitude), crs="EPSG:4326"
)

world = geopandas.read_file(get_path("naturalearth.land"))

# We restrict to France.
bbox_france = [-5.5, 41.0, 10.0, 51.5]
ax = world.clip(bbox_france).plot(color="white", edgecolor="black")

# We can now plot our ``GeoDataFrame``.
gdf.plot(ax=ax, color="red", markersize=20)

# We unlock the map in France
ax.set_xlim(bbox_france[0], bbox_france[2])
ax.set_ylim(bbox_france[1], bbox_france[3])

plt.show()