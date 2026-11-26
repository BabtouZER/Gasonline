from datetime import date

import requests
from reset_database import connect_database


def fetch_stations():
    url = "https://data.economie.gouv.fr/api/explore/v2.1/catalog/datasets/prix-des-carburants-en-france-flux-instantane-v2/records"
    station_records = []
    offset = 0 # start at 0 when requesting the API

    while True:
        response = requests.get(
            url,
            params={"limit": 100, "offset": offset}, # get data 100 by 100
            timeout=15,
        )
        response.raise_for_status() # when there is no more data, an HTTP error occured
        page = response.json()["results"] # transform the json into a dico

        if not page: # the reponse is None when no more data and page = response, so when no more data we get out of the loop
            break

        station_records.extend(page) # add the dicos in the list station_records
        offset += len(page)

    return station_records


def store_station_data():
    station_records = fetch_stations() # get the datas from the API
    connection = connect_database()
    cursor = connection.cursor()
    observed_at = date.today().isoformat() # get today date

    for station in station_records: # see if the station are already inside the DB
        cursor.execute(
            "SELECT id_station FROM Station WHERE id_station = ?",
            (station["id"],),
        )
        if cursor.fetchone() is None: # if not inside the DB, insert it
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
            location_id = cursor.lastrowid # get the last SQLite id that was generated

            cursor.execute(
                """
                INSERT INTO Station (
                    id_station, id_loc, services, opening_schedule
                ) VALUES (?, ?, ?, ?)
                """,
                (
                    station["id"], # use the id provide by the API
                    location_id, # match the id of the Location created
                    station.get("services"),
                    station.get("horaires"),
                ),
            )

        fuel_prices = { # dico filled with the price data of each station
            "GO": station.get("gazole_prix"),
            "SP98": station.get("sp98_prix"),
            "SP95": station.get("sp95_prix"),
            "E10": station.get("e10_prix"),
            "E85": station.get("e85_prix"),
            "GPL": station.get("gplc_prix"),
        }

        for fuel_type, price in fuel_prices.items(): # use dico key and value to fill the Gasoline table link to a station at a certain time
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
