import requests

import pandas as pd
import geopandas
import matplotlib.pyplot as plt
from geodatasets import get_path
import mplcursors
import folium
import subprocess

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
    "sp98_prix": [],
    "adresse": []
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
    data_city_marker["adresse"].append(s.get("adresse"))

print(data_city_marker)

# We create the map
df = pd.DataFrame(data_city_marker)

gdf = geopandas.GeoDataFrame(
    df, geometry=geopandas.points_from_xy(df.Longitude, df.Latitude), crs="EPSG:4326"
)

# Create interactive OpenStreetMap centered on France
m = folium.Map(
    location=[46.603354, 1.888334],
    tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}",
    attr="Tiles &copy; Esri",
    zoom_start=6,
)

# Add points and hover infobubbles from the GeoDataFrame
for _, row in gdf.iterrows():
    tooltip_text = (
        f"<b>Ville : {row['City']}</b><br>"
        f"<b>Adresse : {row['adresse']}</b><br>"
        f"Gazoile: {row['gazole_prix']} €/litre<br>"
        f"Sans plomb 95: {row['sp95_prix']} €/litre<br>"
        f"Superéthanol-E85: {row['e85_prix']} €/litre<br>"
        f"GPL: {row['gplc_prix']} €/litre<br>"
        f"Sans plomb E10: {row['e10_prix']} €/litre<br>"
        f"Sans Plomb 98: {row['sp98_prix']} €/litre"
    )

    folium.CircleMarker(
        location=[row["Latitude"], row["Longitude"]],
        radius=6,
        color="red",
        fill=True,
        fill_color="red",
        fill_opacity=0.85,
        tooltip=folium.Tooltip(tooltip_text),
    ).add_to(m)
    
# Save and open the map in your Windows browser from WSL
m.save("carte_carburants.html")
print("File saved !")