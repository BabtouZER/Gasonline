from contextlib import closing
from datetime import date
from reset_database import connect_database


def lower_price_department(dep = 35, fuel_type = "GO"):
    """Print the 10 lower price stations for a certain fuel type in a department"""
    connection = connect_database()
    cursor = connection.cursor()

    cursor.execute(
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

    rows = cursor.fetchall()
    for row in rows:
        print(row)
    
    connection.close()

lower_price_department()

def fuel_available(station_id):
    """Return fuel available with their price for a station today"""
    with closing(connect_database()) as connection: # Open an SQLite connection in the with block
        return connection.execute(
            """
            SELECT fuel_type, price
            FROM Gasoline
            WHERE id_station = ?
            AND observed_at = ?
            AND price IS NOT NULL
            ORDER BY fuel_type
            """,
            (station_id, date.today().isoformat()),
        ).fetchall() # return the liste compose with tuples (gas_type, gas_price)

# print(fuel_available(5100009))

def list_by_postal_code(postal_code = 35350):
    """Print the station and their fuel with a specified postal code"""
    with closing(connect_database()) as connection: # get the station location and id (to use fuel_available())
        stations = connection.execute(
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

    for station_id, adress, postal_code, city in stations: # print all the info for each station
        fuels = fuel_available(station_id)
        print(f"\nStation {station_id}: {adress}, {postal_code} {city}")
        if fuels:
            for fuel_type, price in fuels:
                print(f"  {fuel_type}: {price}")
        else:
            print("  No fuel prices recorded today.")

# list_by_postal_code()