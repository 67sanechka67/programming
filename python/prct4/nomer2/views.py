from concurrent.futures import ThreadPoolExecutor

import requests
from django.shortcuts import render

URL = "https://dog.ceo/api"


def get_breeds():
    response = requests.get(f"{URL}/breeds/list/all", timeout=10)
    response.raise_for_status()
    return sorted(response.json()["message"])


def get_photo(breed):
    try:
        response = requests.get(f"{URL}/breed/{breed}/images/random", timeout=10)
        response.raise_for_status()
        return response.json()["message"]
    except requests.RequestException:
        return None


def gallery(request):
    query = request.GET.get("breeds", "african, chow, dingo")
    context = {"query": query}
    try:
        breeds = get_breeds()
    except requests.RequestException:
        context["error"] = "Dog API недоступен. Попробуйте позже."
        return render(request, "gallery.html", context)

    context["breeds"] = breeds
    names = [name.strip().lower() for name in query.split(",")]
    selected = list(dict.fromkeys(name for name in names if name))
    valid = [name for name in selected if name in breeds]
    context["unknown"] = [name for name in selected if name not in breeds]
    if not selected:
        context["error"] = "Укажите хотя бы одну породу."
    if valid:
        # Фотографии разных пород можно запрашивать одновременно.
        with ThreadPoolExecutor(max_workers=5) as pool:
            context["photos"] = dict(zip(valid, pool.map(get_photo, valid)))

    return render(request, "gallery.html", context)
