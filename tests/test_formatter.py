import csv
import io

from inbox_action_extractor.formatter import to_csv, to_markdown
from inbox_action_extractor.models import ActionItem


def test_to_markdown_empty_list():
    assert to_markdown([]) == "No action items found.\n"


def test_to_markdown_renders_table_with_placeholders_for_missing_fields():
    items = [
        ActionItem(description="Send the report", owner="Alice", deadline="Friday"),
        ActionItem(description="Follow up with vendor", owner=None, deadline=None),
    ]
    md = to_markdown(items)

    assert "| 1 | Send the report | Alice | Friday |" in md
    assert "| 2 | Follow up with vendor | n/a | n/a |" in md
    assert md.startswith("| # | Action | Owner | Deadline |")


def test_to_markdown_escapes_pipe_characters_in_description():
    items = [ActionItem(description="Fix A | B bug", owner=None, deadline=None)]
    md = to_markdown(items)
    assert "Fix A \\| B bug" in md


def test_to_csv_round_trips_through_csv_reader():
    items = [
        ActionItem(description="Send the report", owner="Alice", deadline="Friday"),
        ActionItem(description="Follow up with vendor", owner=None, deadline=None),
    ]
    rows = list(csv.reader(io.StringIO(to_csv(items))))

    assert rows[0] == ["description", "owner", "deadline"]
    assert rows[1] == ["Send the report", "Alice", "Friday"]
    assert rows[2] == ["Follow up with vendor", "", ""]
