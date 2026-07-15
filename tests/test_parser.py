from inbox_action_extractor.parser import load_text


def test_load_text_passthrough_for_raw_string():
    raw = "Hey team, can you send the report by Friday?"
    assert load_text(raw) == raw


def test_load_text_reads_txt_file(tmp_path):
    p = tmp_path / "thread.txt"
    p.write_text("Please review the deck before Monday.", encoding="utf-8")
    assert load_text(str(p)) == "Please review the deck before Monday."


def test_load_text_extracts_eml_plain_body(tmp_path):
    eml = (
        "From: alice@example.com\n"
        "To: bob@example.com\n"
        "Subject: Q3 numbers\n"
        "Date: Mon, 1 Jan 2026 09:00:00 +0000\n"
        "Content-Type: text/plain; charset=utf-8\n"
        "\n"
        "Bob, can you send the Q3 numbers to finance by Wednesday?\n"
    )
    p = tmp_path / "msg.eml"
    p.write_text(eml, encoding="utf-8")

    result = load_text(str(p))

    assert "From: alice@example.com" in result
    assert "Subject: Q3 numbers" in result
    assert "Bob, can you send the Q3 numbers to finance by Wednesday?" in result


def test_load_text_extracts_eml_multipart_plain_part(tmp_path):
    eml = (
        "From: alice@example.com\n"
        "Subject: Kickoff\n"
        'Content-Type: multipart/alternative; boundary="BOUNDARY"\n'
        "\n"
        "--BOUNDARY\n"
        "Content-Type: text/plain; charset=utf-8\n"
        "\n"
        "Please schedule the kickoff call by end of week.\n"
        "--BOUNDARY\n"
        "Content-Type: text/html; charset=utf-8\n"
        "\n"
        "<p>Please schedule the kickoff call by end of week.</p>\n"
        "--BOUNDARY--\n"
    )
    p = tmp_path / "multipart.eml"
    p.write_text(eml, encoding="utf-8")

    result = load_text(str(p))

    assert "Please schedule the kickoff call by end of week." in result
    assert "<p>" not in result
