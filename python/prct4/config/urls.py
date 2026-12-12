from django.urls import path

from nomer2 import views as dogs
from nomer3 import views as pokemon

urlpatterns = [
    path("", dogs.gallery, name="gallery"),
    path("team/", pokemon.team, name="team"),
    path("team/add/", pokemon.add, name="add"),
    path("team/remove/", pokemon.remove, name="remove"),
    path("team/battle/", pokemon.battle, name="battle"),
]
