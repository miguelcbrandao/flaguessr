import flet as ft
from countries import load_countries
from game import new_game, next_country, answer_right, answer_wrong, is_over


def main(page: ft.Page):
    countries = load_countries()
    game = new_game(countries)
    country = next_country(game)
    answer_text = ft.Text("", size=30)
    score_text = ft.Text(f"Score: {game.score} Lives: {game.lives}")

    def flag_src(country):
        return f"flags/{country.code.lower()}.svg"

    flag_image = ft.Image(src=flag_src(country), width=300)

    def show_answer(e):
        answer_text.value = game.current.name
        button_answer.visible = False
        button_right.visible = True
        button_wrong.visible = True

    def after_answer(output: bool):
        if output:
            answer_right(game)
        else:
            answer_wrong(game)
        if is_over(game):
            # show game over screen
            button_answer.visible = False
            button_right.visible = False
            button_wrong.visible = False
            flag_image.visible = False
            button_restart.visible = True

            answer_text.value = "Game over"
            score_text.value = f"Score: {game.score} Lives: {game.lives}"
        else:
            country = next_country(game)
            flag_image.src = flag_src(country)
            answer_text.value = ""
            button_answer.visible = True
            button_right.visible = False
            button_wrong.visible = False

        score_text.value = f"Score: {game.score} Lives: {game.lives}"

    def right_click(e):
        after_answer(True)

    def wrong_click(e):
        after_answer(False)

    def reset_game():
        nonlocal game
        game = new_game(countries)
        country = next_country(game)
        answer_text.value = ""
        score_text.value = f"Score: {game.score} Lives: {game.lives}"
        flag_image.src = flag_src(country)
        flag_image.visible = True
        button_answer.visible = True
        button_restart.visible = False

    def start_flags():
        reset_game()
        page.navigate("/flags")

    def route_change():
        # Rebuild the stack of screens from scratch to match page.route.
        page.views.clear()

        # Home is always at the bottom of the stack.
        page.views.append(
            ft.View(
                route="/",
                controls=[
                    ft.Text("Home"),
                    ft.Button("Flags", on_click=start_flags),
                ],
            )
        )

        # The game screen sits on top of home, only when we're on its route.
        if page.route == "/flags":
            page.views.append(
                ft.View(
                    route="/flags",
                    appbar=ft.AppBar(
                        title=ft.Text("Flags"),
                        actions=[
                            ft.IconButton(ft.Icons.HOME, on_click=lambda: page.navigate("/")),
                        ],
                    ),
                    controls=[
                        ft.SafeArea(
                            content=ft.Column(
                                controls=[
                                    score_text,
                                    flag_image,
                                    answer_text,
                                    button_answer,
                                    button_right,
                                    button_wrong,
                                    button_restart,
                                ]
                            )
                        )
                    ],
                )
            )

        page.update()

    def view_pop(e):
        # Runs on the back arrow / Android back gesture.
        page.views.remove(e.view)
        page.navigate(page.views[-1].route)

    button_answer = ft.Button("Show answer", on_click=show_answer)
    button_right = ft.Button("got it", on_click=right_click, visible=False)
    button_wrong = ft.Button("missed", on_click=wrong_click, visible=False)
    button_restart = ft.Button("Play again", on_click=reset_game, visible=False)

    page.on_route_change = route_change
    page.on_view_pop = view_pop
    route_change()


ft.run(main, assets_dir="assets")
