import requests
from init_database import *


def lower_price_department(dep, gas_type = "GO"):
    conn = connexion()
    cur = conn.cursor()

    cur.execute(
        f'SELECT TOP 10 adress, postal_code, city, {gas_type} FROM Location WHERE department_code = {dep} '
    )

    rows = cur.fetchall()
    for row in rows:
        print(row)
    
    conn.close()