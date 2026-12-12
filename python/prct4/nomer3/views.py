from random import choice

import requests
from django.contrib import messages
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from pokemon_api import get_pokemon


def find_pokemon(request, name):
    try:
        return get_pokemon(name)
    except requests.RequestException:
        messages.error(request, "PokéAPI недоступен. Попробуйте позже.")
    except ValueError as error:
        messages.error(request, str(error))


def team(request):
    members = request.session.get("team", {})
    name = request.GET.get("name", "").strip().lower()
    result = None
    if "name" in request.GET:
        result = members.get(name) or find_pokemon(request, name)
    return render(request, "team.html", {
        "team": members,
        "query": name,
        "result": result,
    })


@require_POST
def add(request):
    members = request.session.get("team", {})
    name = request.POST.get("name", "").strip().lower()
    pokemon = members.get(name) or find_pokemon(request, name)
    if pokemon:
        # Используем имя из ответа API, даже если при поиске указали номер.
        name = pokemon["name"]
        if name in members:
            messages.info(request, f"{name.capitalize()} уже в команде.")
        else:
            members[name] = pokemon
            request.session["team"] = members
            messages.success(request, f"{name.capitalize()} теперь в команде.")
    return redirect("team")


@require_POST
def remove(request):
    members = request.session.get("team", {})
    name = request.POST.get("name")
    if name in members:
        del members[name]
        request.session["team"] = members
        messages.success(request, f"{name.capitalize()} покинул команду.")
    return redirect("team")


def training_battle(first, second):
    fighters = [first, second]
    hp = [pokemon["stats"]["hp"] for pokemon in fighters]
    speed = [pokemon["stats"]["speed"] for pokemon in fighters]
    if speed[0] == speed[1]:
        turn = choice([0, 1])
    else:
        turn = speed.index(max(speed))

    moves = 0
    while True:
        opponent = 1 - turn
        attack = fighters[turn]["stats"]["attack"]
        defense = fighters[opponent]["stats"]["defense"]
        damage = max(1, 10 * attack // defense)
        hp[opponent] -= damage
        moves += 1
        if hp[opponent] <= 0:
            return fighters[turn]["name"], hp[turn], moves
        turn = opponent


@require_POST
def battle(request):
    members = request.session.get("team", {})
    first = request.POST.get("first")
    second = request.POST.get("second")
    if first == second or first not in members or second not in members:
        messages.error(request, "Выберите двух разных покемонов из команды.")
    else:
        winner, hp, moves = training_battle(members[first], members[second])
        messages.success(
            request,
            f"{first.capitalize()} против {second.capitalize()}. "
            f"Победитель — {winner.capitalize()}! Осталось {hp} HP. Ходов: {moves}.",
        )
    return redirect("team")
