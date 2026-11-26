import pandas as pd
import geopandas
import folium
from folium.plugins import MarkerCluster
from folium.plugins import FloatImage
import ast

from reset_database import *

conn = connect_database()
cur = conn.cursor()
cur.execute('SELECT * FROM Location')
rows = cur.fetchall()

# print(json.dumps(rows))

def get_column_table(cur, column_name):
    try:
        cur.execute(f"""
            SELECT {column_name} FROM Station 
            INNER JOIN Location ON Station.id_loc = Location.id_loc
            ORDER BY Station.id_station
        """)
        return [row[0] for row in cur.fetchall()]
    except sqlite3.OperationalError:
        print(f"The column {column_name} doesn't exist...")

def get_price_gasoline(cur, gasoline_name):
    cur.execute(f"""
        SELECT Gasoline.price FROM Station
        LEFT JOIN Gasoline ON Station.id_station = Gasoline.id_station 
            AND Gasoline.fuel_type = '{gasoline_name}'
            AND Gasoline.observed_at = (SELECT MAX(observed_at) FROM Gasoline)
        ORDER BY Station.id_station
    """)
    return [row[0] for row in cur.fetchall()]

# print(get_price_gasoline(cur, "GO"))
# print([_ for _ in ast.literal_eval(get_column_table(cur, "Station.services")[1])["service"]])

# print(len(["France" for _ in range(len(get_column_table(cur, "lat")))]))
# print(len(get_column_table(cur, "Location.city")))
# print(len(get_column_table(cur, "lat")))
# print(len(get_column_table(cur, "long")))
# print(len(get_price_gasoline(cur, "GO")))
# print(len(get_price_gasoline(cur, "SP95")))
# print(len(get_price_gasoline(cur, "E85")))
# print(len(get_price_gasoline(cur, "GPL")))
# print(len(get_price_gasoline(cur, "E10")))
# print(len(get_price_gasoline(cur, "SP98")))
# print(len(get_column_table(cur, "Location.adress")))

print("We collect the data...")
data_city_marker = {
    "City": get_column_table(cur, "Location.city"),
    "Country": ["France" for _ in range(len(get_column_table(cur, "lat")))],
    "Latitude": get_column_table(cur, "lat"),
    "Longitude": get_column_table(cur, "long"),
    "gazole_prix": get_price_gasoline(cur, "GO"),
    "sp95_prix": get_price_gasoline(cur, "SP95"),
    "e85_prix": get_price_gasoline(cur, "E85"),
    "gplc_prix": get_price_gasoline(cur, "GPL"),
    "e10_prix": get_price_gasoline(cur, "E10"),
    "sp98_prix": get_price_gasoline(cur, "SP98"),
    "adresse": get_column_table(cur, "Location.adress"),
    "services": get_column_table(cur, "Station.services")
}

# print(data_city_marker)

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

folium.plugins.Fullscreen(
    position="topright",
    title="Expand me",
    title_cancel="Exit me",
    force_separate_button=True,
).add_to(m)

FloatImage(
    "rsc/logo.png",
    bottom=3,       # Proche du bord bas de l'écran (3 %)
    left=2,         # Proche du bord gauche de l'écran (2 %)
    width="200px"   # Image plus grande (augmentez à 250px ou 300px si besoin)
).add_to(m)

favicon_html = """
<title>Carte des carburants en France</title>
<link rel="icon" type="image/png" href="rsc/logo.png">
"""

m.get_root().header.add_child(folium.Element(favicon_html))

# Marker groups
marker_cluster = MarkerCluster().add_to(m)

# Add points and hover infobubbles from the GeoDataFrame
print("We add the markers on the map...")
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
    
    if pd.notna(row['services']):
        services_data = ast.literal_eval(str(row['services']))
        liste_services = ", ".join(services_data.get("service", []))
    else:
        liste_services = "Aucun service renseigné"

    description = {
        "popup": 
            f"<b>Ville : {row['City']}</b><br>"
            f"<b>Adresse : {row['adresse']}</b><br>"
            f"<b>Services : </b><br>{liste_services}",
    }

    folium.CircleMarker(
        location=[row["Latitude"], row["Longitude"]],
        radius=6,   
        color="red",
        fill=True,
        fill_color="red",
        fill_opacity=0.85,
        tooltip=folium.Tooltip(tooltip_text),
        **description
    ).add_to(marker_cluster)
    
# Save and open the map in your Windows browser from WSL
print("We save the HTML file...")
m.save("carte_carburants.html")
print("File saved !")