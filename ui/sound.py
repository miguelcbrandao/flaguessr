"""Sound effects playback using flet-audio."""

import logging

import flet_audio as fta

logger = logging.getLogger(__name__)

SOUNDS = {
    "confirmation": "sounds/right_glass.wav",
    "click": "sounds/click.wav",
    "error": "sounds/wrong.wav",
    "select": "sounds/select.wav",
    "bong": "sounds/bong.wav",
    "win": "sounds/win.mp3",
    "game_over": "sounds/game_over.wav",
}
SOUND_CONTEXT = fta.AudioContext(focus=fta.AudioFocus.MIX_WITH_OTHERS)

_player = None


class SoundPlayer:
    """Preloads sound effects and plays them when enabled in preferences."""

    def __init__(self, page, preferences, audio_factory=fta.Audio):
        self._page = page
        self._preferences = preferences
        self._players = {
            name: audio_factory(
                src=src,
                release_mode=fta.ReleaseMode.STOP,
                context=SOUND_CONTEXT,
            )
            for name, src in SOUNDS.items()
        }

    def play(self, name: str) -> None:
        volume = self._preferences.sfx_volume
        if volume <= 0:
            return
        player = self._players.get(name)
        if player is not None:
            self._page.run_task(self._play, player, volume)

    async def _play(self, player, volume) -> None:
        try:
            if player.volume != volume:
                player.volume = volume
                player.update()
            await player.play()
        except Exception as exc:
            logger.warning("Failed to play sound %s: %s", player.src, exc)


def init(page, preferences) -> SoundPlayer:
    global _player
    _player = SoundPlayer(page, preferences)
    return _player


def play(name: str) -> None:
    if _player is not None:
        _player.play(name)
