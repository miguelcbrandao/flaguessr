import flet as ft


@ft.control("InAppReview")
class InAppReview(ft.Service):
    """Google Play's in-app review dialog."""

    async def request_review(self) -> bool:
        """True if the request reached Play. Play alone decides whether the dialog
        shows, and never says if the player rated."""
        return await self._invoke_method("request_review")
