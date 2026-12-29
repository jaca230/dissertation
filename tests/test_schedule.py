import pytest

from scripts.schedule.generate import ROOT, parse_plan


def test_dissertation_plan():
    plan = parse_plan((ROOT / "SCHEDULE.md").read_text())
    days = plan["days"]
    assert [d["phase"] for d in days] == ["Writing"] * 19 + ["Review"] * 4
    tasks = [task for day in days for task in day["tasks"]]
    assert len({t["id"] for t in tasks}) == len(tasks)
    assert sum(t["id"][0].isdigit() for t in tasks) == 37
    assert sum(bool(t.get("detail")) for t in tasks) == 7
    assert plan["daysOff"] == ["2027-01-01", "2027-01-18"]
    assert days[-1]["daily"] == "2027-01-17"
    assert days[-1]["weekdays"] == "2027-01-29"


def test_duplicate_progress_keys():
    text = (ROOT / "SCHEDULE.md").read_text()
    with pytest.raises(ValueError, match="Duplicate section"):
        parse_plan(text.replace("1.4.1 Software chain", "1.1.4 Software chain"))
