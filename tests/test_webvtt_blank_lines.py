def test_webvtt_embedded_blank_lines_do_not_end_cue():
    from services.srt_parser import escape_webvtt_text

    for markup in (True, False):
        assert escape_webvtt_text("one\r\n \r\ntwo", preserve_markup=markup) == "one\ntwo"
    dialogue = "\n<i>one</i>\n\n\ttwo & three\r\n"
    assert escape_webvtt_text(dialogue) == "<i>one</i>\n\ttwo &amp; three"
    assert escape_webvtt_text(dialogue, preserve_markup=False) == "&lt;i>one&lt;/i>\n\ttwo &amp; three"


def test_webvtt_null_does_not_truncate_dialogue():
    from services.srt_parser import escape_webvtt_text

    for markup in (True, False):
        assert escape_webvtt_text("one\x00two & three", preserve_markup=markup) == (
            "one\ufffdtwo &amp; three"
        )
