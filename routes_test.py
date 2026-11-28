# Experiment: learn Flet routes/views before touching main.py.
# Every ___ is a PLACEHOLDER: replace it with real code. The file won't run until you do.

import flet as ft


def main(page: ft.Page):

    def route_change():
        # Rebuild the stack of screens from scratch to match page.route.
        page.views.clear()

        # Home is always at the bottom of the stack.
        page.views.append(
            ft.View(
                route="/",
                controls=[
                    ft.Text("Home"),
                    ft.Button("Flags", on_click=lambda: page.navigate("/flags")),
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
                        actions=[ft.IconButton(ft.Icons.HOME, on_click=lambda: page.navigate("/"))],
                    ),
                    controls=[ft.Text("Game goes here")],
                )
            )

        page.update()

    def view_pop(e):
        # Runs on the back arrow / Android back gesture.
        # e.view is the view being popped.
        page.views.remove(e.view)  # 1. remove e.view from the stack
        page.navigate(page.views[-1].route)  # 2. navigate to the route of the view that is now on top

    page.on_route_change = route_change
    page.on_view_pop = view_pop
    route_change()  # build the first screen


ft.run(main)
