import sqlite3

from pathlib import Path
DB = str(Path(__file__).with_name('database.db'))

def connexion():
    conn = sqlite3.connect(DB)
    conn.execute('PRAGMA foreign_keys = ON')
    return conn

def create_tables(conn):
    conn.executescript('''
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
        fuel_type TEXT NOT NULL,
        price REAL NOT NULL,
        observed_at TEXT NOT NULL,
        UNIQUE (id_station, fuel_type, observed_at)
    );
    ''')
    conn.commit()

if __name__ == "__main__":
    Path(DB).unlink(missing_ok=True)  # Deletes the existing database and all its data
    conn = connexion()
    create_tables(conn)
    print("Database has been created :", DB)
    conn.close()