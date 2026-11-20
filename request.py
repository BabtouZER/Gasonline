import requests

url = "https://data.economie.gouv.fr/api/explore/v2.1/catalog/datasets/prix-des-carburants-en-france-flux-instantane-v2/records"
response = requests.get(url, params={"limit": 5}, timeout=15)
response.raise_for_status()

stations = response.json()["results"]
for s in stations:
    print(s.get("ville"), "-", s.get("adresse"), "| Gazole:", s.get("gazole_prix"))