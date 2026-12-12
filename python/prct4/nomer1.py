import requests

from pokemon_api import get_names, get_pokemon


def main():
    try:
        for number, name in enumerate(get_names(), start=1):
            print(f"{number}. {name}")

        name = input("Имя покемона: ")
        pokemon = get_pokemon(name)
    except requests.RequestException:
        print("Не удалось получить данные из PokéAPI. Попробуйте позже.")
        return
    except ValueError as error:
        print(error)
        return

    print("Имя:", pokemon["name"])
    print("Тип:", ", ".join(pokemon["types"]))
    print("Вес:", pokemon["weight"], "кг")
    print("Рост:", pokemon["height"], "м")
    print("Способности:", ", ".join(pokemon["abilities"]))


if __name__ == "__main__":
    main()
