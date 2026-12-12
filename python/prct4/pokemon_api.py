import re

import requests

URL = "https://pokeapi.co/api/v2/pokemon"


def get_names():
    response = requests.get(URL, params={"limit": 20}, timeout=10)
    response.raise_for_status()
    return [item["name"] for item in response.json()["results"]]


def get_pokemon(name):
    name = name.strip().lower()
    if not re.fullmatch(r"[a-z0-9-]+", name):
        raise ValueError("Введите имя покемона латиницей.")

    response = requests.get(f"{URL}/{name}", timeout=10)
    if response.status_code == 404:
        raise ValueError("Покемон не найден.")
    response.raise_for_status()
    data = response.json()

    # PokéAPI передаёт вес в гектограммах, а рост в дециметрах.
    return {
        "name": data["name"],
        "types": [item["type"]["name"] for item in data["types"]],
        "weight": data["weight"] / 10,
        "height": data["height"] / 10,
        "abilities": [item["ability"]["name"] for item in data["abilities"]],
        "stats": {item["stat"]["name"]: item["base_stat"] for item in data["stats"]},
    }
