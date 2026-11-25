from datetime import date

import requests
from init_database import *


def request_api():
    url = "https://data.economie.gouv.fr/api/explore/v2.1/catalog/datasets/prix-des-carburants-en-france-flux-instantane-v2/records"
    stations = []
    offset = 0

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

        stations.extend(page)
        offset += len(page)

    return stations


def insert_data():
    stations = request_api()
    conn = connexion()
    cur = conn.cursor()
    observed_at = date.today().isoformat()

    for s in stations:
        cur.execute(
            "SELECT id_station FROM Station WHERE id_station = ?",
            (s["id"],),
        )
        if cur.fetchone() is None:
            cur.execute(
                """
                INSERT INTO Location (
                    lat, long, region, department_code, city, postal_code, adress
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    s["geom"]["lat"],
                    s["geom"]["lon"],
                    s["region"],
                    s["code_departement"],
                    s["ville"],
                    s["cp"],
                    s["adresse"],
                ),
            )
            id_loc = cur.lastrowid

            cur.execute(
                """
                INSERT INTO Station (
                    id_station, id_loc, services, opening_schedule
                ) VALUES (?, ?, ?, ?)
                """,
                (
                    s["id"],
                    id_loc,
                    s.get("services"),
                    s.get("horaires"),
                ),
            )

        prices = {
            "Gazole": s.get("gazole_prix"),
            "SP95": s.get("sp95_prix"),
            "E85": s.get("e85_prix"),
            "GPLc": s.get("gplc_prix"),
            "E10": s.get("e10_prix"),
            "SP98": s.get("sp98_prix"),
        }

        for fuel_type, price in prices.items():
            if price is not None:
                cur.execute(
                    """
                    INSERT INTO Gasoline (id_station, fuel_type, price, observed_at)
                    VALUES (?, ?, ?, ?)
                    ON CONFLICT (id_station, fuel_type, observed_at) DO NOTHING
                    """,
                    (s["id"], fuel_type, price, observed_at),
                )

    conn.commit()
    conn.close()


if __name__ == "__main__":
    insert_data()