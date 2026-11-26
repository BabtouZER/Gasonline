from datetime import date

import requests
from reset_database import connect_database


def fetch_stations():
    url = "https://data.economie.gouv.fr/api/explore/v2.1/catalog/datasets/prix-des-carburants-en-france-flux-instantane-v2/records"
    station_records = []
    offset = 0
    
    print("We get the data from the API...")
    while True:
        response = requests.get(
            url,
            params={"limit": 100, "offset": offset},
            timeout=15,
        )
        response.raise_for_status()
        page = response.json()["results"]

        if not page:
            break

        station_records.extend(page)
        offset += len(page)

    return station_records


def store_station_data():
    station_records = fetch_stations()
    connection = connect_database()
    cursor = connection.cursor()
    observed_at = date.today().isoformat()

    print("We put the data from the API into the database...")
    for station in station_records:
        cursor.execute(
            "SELECT id_station FROM Station WHERE id_station = ?",
            (station["id"],),
        )
        if cursor.fetchone() is None:
            cursor.execute(
                """
                INSERT INTO Location (
                    lat, long, region, department_code, city, postal_code, adress
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    station["geom"]["lat"],
                    station["geom"]["lon"],
                    station["region"],
                    station["code_departement"],
                    station["ville"],
                    station["cp"],
                    station["adresse"],
                ),
            )
            location_id = cursor.lastrowid

            cursor.execute(
                """
                INSERT INTO Station (
                    id_station, id_loc, services, opening_schedule
                ) VALUES (?, ?, ?, ?)
                """,
                (
                    station["id"],
                    location_id,
                    station.get("services"),
                    station.get("horaires"),
                ),
            )

        fuel_prices = {
            "GO": station.get("gazole_prix"),
            "SP98": station.get("sp98_prix"),
            "SP95": station.get("sp95_prix"),
            "E10": station.get("e10_prix"),
            "E85": station.get("e85_prix"),
            "GPL": station.get("gplc_prix"),
        }

        for fuel_type, price in fuel_prices.items():
            cursor.execute(
                """
                INSERT INTO Gasoline (id_station, fuel_type, price, observed_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT (id_station, fuel_type, observed_at) DO NOTHING
                """,
                (station["id"], fuel_type, price, observed_at),
            )
    
    print("Database is full !")
    connection.commit()
    connection.close()


if __name__ == "__main__":
    store_station_data()
