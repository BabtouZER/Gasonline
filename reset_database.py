import sqlite3

from pathlib import Path
DATABASE_PATH = Path(__file__).with_name("database.db")


def connect_database():
    print("Connection to the database...")
    connection = sqlite3.connect(DATABASE_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def create_tables(connection):
    print("Creation of the tables...")
    connection.executescript(
        """
    CREATE TABLE IF NOT EXISTS Station (
        id_station INTEGER PRIMARY KEY,
        id_loc INTEGER NOT NULL,
        services TEXT,
        opening_schedule TEXT,
        FOREIGN KEY (id_loc) REFERENCES Location(id_loc)
    );
    CREATE TABLE IF NOT EXISTS Location (
        id_loc INTEGER PRIMARY KEY,
        lat REAL NOT NULL,
        long REAL NOT NULL,
        region TEXT,
        department_code INTEGER,
        city TEXT,
        postal_code INTEGER,
        adress TEXT
    );
    CREATE TABLE IF NOT EXISTS Gasoline (
        id_price INTEGER PRIMARY KEY,
        id_station INTEGER NOT NULL REFERENCES Station(id_station),
        fuel_type TEXT,
        price REAL,
        observed_at TEXT NOT NULL,
        UNIQUE (id_station, fuel_type, observed_at)
    );
    """
    )
    connection.commit()


if __name__ == "__main__":
    DATABASE_PATH.unlink(missing_ok=True)
    connection = connect_database()
    create_tables(connection)
    print("Database has been created:", DATABASE_PATH)
    connection.close()