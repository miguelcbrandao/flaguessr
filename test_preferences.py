# Tests for ui/preferences.py (the parts that don't need the device).

from ui.preferences import DEFAULT_FEEDBACK, FEEDBACK_SPEEDS, PreferenceStore


def test_defaults_before_loading():
    prefs = PreferenceStore()
    assert prefs.colorblind is False
    assert prefs.feedback_speed == DEFAULT_FEEDBACK


def test_default_speed_keeps_the_old_half_second():
    # Before Settings existed, feedback lasted 0.5 s; the default must not change that.
    assert FEEDBACK_SPEEDS[DEFAULT_FEEDBACK] == 0.5


def test_speeds_get_slower_in_order():
    seconds = list(FEEDBACK_SPEEDS.values())
    assert seconds == sorted(seconds)
