from io import StringIO
from unittest.mock import patch

import requests
from django.test import TestCase

import nomer1


class ConsoleTests(TestCase):
    @patch("pokemon_api.requests.get")
    def test_search_outside_first_twenty(self, get):
        get.return_value.json.side_effect = [
            {"results": [{"name": f"pokemon{i}"} for i in range(1, 21)]},
            {
                "name": "clefairy", "weight": 75, "height": 6,
                "types": [{"type": {"name": "fairy"}}],
                "abilities": [{"ability": {"name": "cute-charm"}}],
                "stats": [],
            },
        ]
        with patch("builtins.input", return_value=" Clefairy "), patch("sys.stdout", new=StringIO()) as output:
            nomer1.main()
        self.assertEqual(get.call_args_list[0].kwargs["params"], {"limit": 20})
        self.assertTrue(get.call_args.args[0].endswith("/clefairy"))
        for text in ("20. pokemon20", "clefairy", "fairy", "7.5 кг", "0.6 м", "cute-charm"):
            self.assertIn(text, output.getvalue())


class GalleryTests(TestCase):
    @patch("nomer2.views.get_breeds", return_value=["chow", "dingo"])
    @patch("nomer2.views.get_photo", side_effect=lambda breed: f"/{breed}.jpg")
    def test_several_breeds(self, photo, breeds):
        page = self.client.get("/", {"breeds": "Chow, dingo, chow, unknown, "})
        self.assertContains(page, "<li>", count=2)
        self.assertContains(page, "/chow.jpg", count=1)
        self.assertContains(page, "/dingo.jpg", count=1)
        self.assertContains(page, "Не найдены породы: unknown")
        self.assertEqual(photo.call_count, 2)

    @patch("nomer2.views.get_breeds", side_effect=requests.Timeout)
    def test_timeout(self, breeds):
        self.assertContains(self.client.get("/"), "Dog API недоступен")


class TeamTests(TestCase):
    def setUp(self):
        first = {"name": "pikachu", "stats": {"hp": 35, "attack": 55, "defense": 40, "speed": 90}}
        second = {"name": "clefairy", "stats": {"hp": 70, "attack": 45, "defense": 48, "speed": 35}}
        with patch("nomer3.views.get_pokemon", side_effect=[first, second]):
            self.client.post("/team/add/", {"name": "pikachu"})
            self.client.post("/team/add/", {"name": "clefairy"})

    def test_search_duplicate_and_remove(self):
        page = self.client.get("/team/", {"name": "Pikachu"})
        self.assertContains(page, "Уже в команде")
        self.client.post("/team/add/", {"name": " PIKACHU "})
        self.assertEqual(len(self.client.session["team"]), 2)
        self.client.post("/team/remove/", {"name": "pikachu"})
        self.assertEqual(list(self.client.session["team"]), ["clefairy"])

    def test_battle_preserves_health(self):
        before = self.client.session["team"]
        page = self.client.post("/team/battle/", {"first": "pikachu", "second": "clefairy"}, follow=True)
        self.assertContains(page, "Победитель — Clefairy! Осталось 26 HP. Ходов: 8.")
        self.assertEqual(self.client.session["team"], before)

    def test_invalid_opponents(self):
        for opponent in ("pikachu", "unknown"):
            page = self.client.post("/team/battle/", {"first": "pikachu", "second": opponent}, follow=True)
            self.assertContains(page, "Выберите двух разных покемонов")
