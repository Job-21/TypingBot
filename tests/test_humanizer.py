from core.humanizer import Humanizer


def test_humanization_levels_produce_positive_delays():
    for level in ("low", "medium", "high"):
        humanizer = Humanizer(level)
        humanizer.set_base_delay(0.05)
        assert humanizer.delay_for("a", " ") > 0


def test_punctuation_has_extra_pause():
    humanizer = Humanizer("high")
    humanizer.set_base_delay(0.05)
    assert humanizer.delay_for(".", " ") > humanizer.delay_for("a", " ")
