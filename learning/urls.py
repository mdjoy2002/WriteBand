from django.urls import path

from . import views


app_name = "learning"
urlpatterns = [
    path("", views.index, name="index"),
    path("favorites/", views.favorites, name="favorites"),
    path("favorites/<slug:slug>/toggle/", views.toggle_favorite, name="toggle_favorite"),
    path("vocabulary/", views.vocabulary, name="vocabulary"),
    path("vocabulary/practice/", views.vocabulary_practice, name="vocabulary_practice"),
    path("vocabulary/test/", views.vocabulary_test, name="vocabulary_test"),
    path("vocabulary/own-test/", views.own_vocabulary_test, name="own_vocabulary_test"),
    path("dictionary/", views.dictionary, name="dictionary"),
    path("grammar/rules/", views.grammar_guide, name="grammar_guide"),
    path("grammar/test/", views.grammar_test, name="grammar_test"),
    path(
        "vocabulary/<int:pk>/toggle-learned/",
        views.toggle_vocabulary_learned,
        name="toggle_vocabulary_learned",
    ),
    path(
        "vocabulary/<int:pk>/delete/",
        views.delete_vocabulary,
        name="delete_vocabulary",
    ),
    path("grammar/", views.grammar, name="grammar"),
    path("daily-challenge/", views.daily_challenge, name="daily_challenge"),
    path("weakness-practice/", views.weakness_practice, name="weakness_practice"),
]
