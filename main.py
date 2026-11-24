import flet as ft
from countries import load_countries
from game import new_game, next_country


def main(page: ft.Page):
    game  =  new_game(load_countries())
    country = next_country(game)
    flag_code = ft.Text(country.code, size=60)
    answer_text = ft.Text("", size=30)

    def show_answer(e):
        answer_text.value = game.current.name

    page.add(
        flag_code,
        answer_text,
        ft.Button("Show answer", on_click=show_answer)
    )

ft.run(main)