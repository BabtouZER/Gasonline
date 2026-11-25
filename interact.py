import requests
from contextlib import closing
from datetime import date
from init_database import *


def lower_price_department(dep, fuel_type = "GO"):
    conn = connexion()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT Location.adress, Location.postal_code, Location.city, Gasoline.fuel_type, Gasoline.price
        FROM Station
        JOIN Location ON Station.id_loc = Location.id_loc
        JOIN Gasoline ON Gasoline.id_station = Station.id_station
        WHERE Location.department_code = ?
        AND Gasoline.fuel_type = ?
        AND Gasoline.price IS NOT NULL
        ORDER BY Gasoline.price ASC
        LIMIT 10
        """,
        (dep, fuel_type),
    )

    rows = cur.fetchall()
    print(rows)
    for row in rows:
        print(row)
    
    conn.close()

def fuel_available(station_id):
    with closing(connexion()) as conn:
        return conn.execute(
            """
            SELECT fuel_type, price
            FROM Gasoline
            WHERE id_station = ?
            AND observed_at = ?
            AND price IS NOT NULL
            ORDER BY fuel_type
            """,
            (station_id, date.today().isoformat()),
        ).fetchall()

def list_by_postal_code(postal_code):
    with closing(connexion()) as conn:
        stations = conn.execute(
            """
            SELECT Station.id_station, Location.adress,
                   Location.postal_code, Location.city
            FROM Station
            JOIN Location ON Station.id_loc = Location.id_loc
            WHERE Location.postal_code = ?
            ORDER BY Location.city, Location.adress, Station.id_station
            """,
            (postal_code,),
        ).fetchall()

    for station_id, adress, postal_code, city in stations:
        fuels = fuel_available(station_id)
        print(f"\nStation {station_id}: {adress}, {postal_code} {city}")
        if fuels:
            for fuel_type, price in fuels:
                print(f"  {fuel_type}: {price}")
        else:
            print("  No fuel prices recorded today.")

list_by_postal_code(35520)