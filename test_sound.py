import inspect
from pathlib import Path
from types import SimpleNamespace

from ui.sound import SOUNDS, SoundPlayer
from ui.widgets import with_sfx


def run_coro(coro):
    try:
        coro.send(None)
    except StopIteration:
        pass


class FakeAudio:
    def __init__(self, src, release_mode, context):
        self.src = src
        self.played = 0
        self.volume = 1.0

    def update(self):
        pass

    async def play(self):
        self.played += 1


class FakePage:
    def run_task(self, fn, *args):
        run_coro(fn(*args))


def test_every_sound_asset_exists():
    assets = Path(__file__).resolve().parent / "assets"
    for name, src in SOUNDS.items():
        assert (assets / src).is_file(), name


def test_sound_player_respects_preference_and_unknown_names():
    prefs = SimpleNamespace(sfx_volume=0.25)
    players = {}

    def make_audio(src, release_mode, context):
        audio = FakeAudio(src, release_mode, context)
        players[src] = audio
        return audio

    sp = SoundPlayer(FakePage(), prefs, audio_factory=make_audio)
    sp.play("click")
    assert players[SOUNDS["click"]].played == 1
    assert players[SOUNDS["click"]].volume == 0.25

    prefs.sfx_volume = 0  # the slider at 0% means off
    sp.play("click")
    assert players[SOUNDS["click"]].played == 1

    prefs.sfx_volume = 0.05
    sp.play("click")
    assert players[SOUNDS["click"]].played == 2
    assert players[SOUNDS["click"]].volume == 0.05

    prefs.sfx_volume = 1.0
    sp.play("does_not_exist")
    assert sum(p.played for p in players.values()) == 2


def test_with_sfx_preserves_signature_and_async(monkeypatch):
    played = []
    monkeypatch.setattr("ui.widgets.play", played.append)

    calls = []

    def sync_zero():
        calls.append("zero")

    def sync_event(e):
        calls.append(("event", e))

    async def async_zero():
        calls.append("async")

    w_zero = with_sfx(sync_zero, "click")
    w_event = with_sfx(sync_event, "bong")
    w_async = with_sfx(async_zero, "select")

    assert len(inspect.signature(w_zero).parameters) == 0
    assert len(inspect.signature(w_event).parameters) == 1
    assert inspect.iscoroutinefunction(w_async)
    assert with_sfx(sync_zero, None) is sync_zero

    w_zero()
    w_event("evt")
    run_coro(w_async())

    assert played == ["click", "bong", "select"]
    assert calls == ["zero", ("event", "evt"), "async"]
