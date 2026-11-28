import flet as ft
from countries import load_countries
from game import new_game, next_country, answer_right, answer_wrong, is_over


def main(page: ft.Page):
    countries = load_countries()
    game = new_game(countries)
    country = next_country(game)
    answer_text = ft.Text("", size=30, text_align=ft.TextAlign.CENTER)
    score_text = ft.Text(f"Score: {game.score} Lives: {game.lives}")

    def flag_src(country):
        return f"flags/{country.code.lower()}.svg"

    # Flags have different proportions. A fixed box with fit=CONTAIN scales each
    # flag to fit inside it, so the flag's size never pushes the buttons around.
    flag_image = ft.Image(
        src=flag_src(country), width=300, height=200, fit=ft.BoxFit.CONTAIN
    )
    flag_box = ft.Container(
        content=flag_image, width=300, height=200, alignment=ft.Alignment.CENTER
    )

    # Fixed-height slot for the answer: empty or a long two-line name
    # takes the same space, so the buttons below stay in place.
    answer_box = ft.Container(
        content=answer_text, width=300, height=90, alignment=ft.Alignment.CENTER
    )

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
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                vertical_alignment=ft.MainAxisAlignment.CENTER,
                spacing=30,
                controls=[
                    ft.Text("Flaguessr", size=48, weight=ft.FontWeight.BOLD),
                    ft.Button(
                        content=ft.Text("Flags", size=20),
                        width=220,
                        height=56,
                        on_click=start_flags,
                    ),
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
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.SafeArea(
                            content=ft.Column(
                                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                spacing=20,
                                controls=[
                                    score_text,
                                    flag_box,
                                    answer_box,
                                    # Only one of these is visible at a time, and they
                                    # all sit in the same spot under the answer.
                                    button_answer,
                                    ft.Row(
                                        controls=[button_right, button_wrong],
                                        alignment=ft.MainAxisAlignment.CENTER,
                                        spacing=20,
                                    ),
                                    button_restart,
                                ],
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
