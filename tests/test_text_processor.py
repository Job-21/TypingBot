from core.text_processor import character_count, split_for_typing


def test_character_count_normalizes_line_endings():
    assert character_count("one\r\ntwo\rthree") == 13


def test_split_for_typing_preserves_text_semantics():
    text = "First line\r\nSecond\tline\rThird"
    assert split_for_typing(text) == "First line\nSecond\tline\nThird"
