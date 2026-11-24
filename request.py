import requests

import pandas as pd
import geopandas
import matplotlib.pyplot as plt
from geodatasets import get_path
import mplcursors

url = "https://data.economie.gouv.fr/api/explore/v2.1/catalog/datasets/prix-des-carburants-en-france-flux-instantane-v2/records"
response = requests.get(url, params={"limit": 100}, timeout=15)
response.raise_for_status()

stations = response.json()["results"]

data_city_marker = {
    "City": [],
    "Country": [],
    "Latitude": [],
    "Longitude": [],
    "gazole_prix": [],
    "sp95_prix": [],
    "e85_prix": [],
    "gplc_prix": [],
    "e10_prix": [],
    "sp98_prix": []
}


for s in stations:
    print(s.get("ville"), "-", s.get("adresse"), "| Gazole:", s.get("gazole_prix"), "| Latitude:", s.get("geom")["lat"], "| Longitude:", s.get("geom")["lon"])
    data_city_marker["City"].append(s.get("ville"))
    data_city_marker["Country"].append("France")
    data_city_marker["Latitude"].append(s.get("geom")["lat"])
    data_city_marker["Longitude"].append(s.get("geom")["lon"])
    data_city_marker["gazole_prix"].append(s.get("gazole_prix"))
    data_city_marker["sp95_prix"].append(s.get("sp95_prix"))
    data_city_marker["e85_prix"].append(s.get("e85_prix"))
    data_city_marker["gplc_prix"].append(s.get("gplc_prix"))
    data_city_marker["e10_prix"].append(s.get("e10_prix"))
    data_city_marker["sp98_prix"].append(s.get("sp98_prix"))

print(data_city_marker)

# We create the map
df = pd.DataFrame(data_city_marker)

gdf = geopandas.GeoDataFrame(
    df, geometry=geopandas.points_from_xy(df.Longitude, df.Latitude), crs="EPSG:4326"
)

world = geopandas.read_file(get_path("naturalearth.land"))

# We restrict to France.
bbox_france = [-5.5, 41.0, 10.0, 51.5]
ax = world.clip(bbox_france).plot(color="white", edgecolor="black")

# We can now plot our ``GeoDataFrame``.
stations = gdf.plot(ax=ax, color="red", markersize=20)

# We unlock the map in France
ax.set_xlim(bbox_france[0], bbox_france[2])
ax.set_ylim(bbox_france[1], bbox_france[3])

# We add an infobubble in each points :
cursor = mplcursors.cursor(ax.collections[-1], hover=True)

@cursor.connect("add")
def on_add(sel):
    row = gdf.iloc[sel.index]
    sel.annotation.set_text(f"Ville : {row['City']}\ngazole_prix: {row['gazole_prix']}\nsp95_prix: {row['sp95_prix']}\ne85_prix: {row['e85_prix']}\ngplc_prix: {row['gplc_prix']}\ne10_prix: {row['e10_prix']}\nsp98_prix: {row['sp98_prix']}")
    sel.annotation.get_bbox_patch().set(fc="white", alpha=0.9)

plt.show()