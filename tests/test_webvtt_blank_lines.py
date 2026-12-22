from backend.services.srt_parser import escape_webvtt_text


def test_webvtt_embedded_blank_lines_do_not_end_cue():
    for markup in (True, False):
        assert escape_webvtt_text("one\r\n \r\ntwo", preserve_markup=markup) == "one\ntwo"
