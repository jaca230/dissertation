"""Build a self-contained local dashboard from the dissertation schedule."""

import json
import re
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent


def parse_plan(text):
    """Read the two Markdown tables. Section numbers are persistent task IDs."""
    descriptions = dict(
        re.findall(r"^- \[.\] \*\*([\d.]+) .*?\*\* — (.+)$", text, re.MULTILINE)
    )
    year = int(re.search(r"December dates are in (\d{4})", text)[1])
    days = []
    seen = set()
    reviews = 0

    def iso(value):
        month, day = value.split()
        m = [
            "Jan",
            "Feb",
            "Mar",
            "Apr",
            "May",
            "Jun",
            "Jul",
            "Aug",
            "Sep",
            "Oct",
            "Nov",
            "Dec",
        ].index(month) + 1
        return date(year + (m < 12), m, int(day)).isoformat()

    for line in text.splitlines():
        if not line.startswith("|"):
            continue
        cells = [cell.strip().strip("*") for cell in line.strip("|").split("|")]
        if cells[0].isdigit():
            _day, daily, weekdays, first, second, appendix = cells
            tasks = []
            for slot in (first, second):
                num, title = slot.split(" ", 1)
                if not re.fullmatch(r"\d+(\.\d+)+", num):
                    if slot.startswith("Catch up"):
                        continue
                    raise ValueError(f"Missing section number in {slot}")
                if num in seen:
                    raise ValueError(f"Duplicate section {num}")
                seen.add(num)
                tasks.append(
                    {"id": num, "title": title, "detail": descriptions.get(num)}
                )
            tasks.append({"id": "appendix-" + first.split()[0], "title": appendix})
            phase = "Writing"
        elif len(cells) == 3 and re.fullmatch(r"[A-Z][a-z]{2} \d+", cells[0]):
            daily, weekdays, title = cells
            phase = "Review"
            reviews += 1
            tasks = [{"id": f"review-{reviews}", "title": title}]
        else:
            continue
        days.append(
            {
                "phase": phase,
                "daily": iso(daily),
                "weekdays": iso(weekdays),
                "tasks": tasks,
            }
        )
    if not seen or not days or days[-1]["phase"] != "Review":
        raise ValueError("Expected writing and review tables in SCHEDULE.md")
    for mode in ("daily", "weekdays"):
        dates = [d[mode] for d in days]
        if sorted(set(dates)) != dates:
            raise ValueError(f"Check {mode} dates for duplicates or ordering")
    # Retain intentional weekdays off when the user shifts the starting date.
    start = date.fromisoformat(days[0]["weekdays"])
    dates = {d["weekdays"] for d in days}
    days_off = []
    while start.isoformat() < days[-1]["weekdays"]:
        if start.weekday() < 5 and start.isoformat() not in dates:
            days_off.append(start.isoformat())
        start += timedelta(days=1)
    return {"days": days, "daysOff": days_off}


def dashboard(root=ROOT):
    plan = parse_plan((root / "SCHEDULE.md").read_text(encoding="utf-8"))
    template = (HERE / "dashboard.html").read_text(encoding="utf-8")
    data = json.dumps(plan, ensure_ascii=False).replace("<", r"\u003c")
    return template.replace("/*PLAN*/", data)


def main():
    output = ROOT / "build/schedule.html"
    output.parent.mkdir(exist_ok=True)
    output.write_text(dashboard(), encoding="utf-8")
    print(output.as_uri())
    print("For repository saves, run make schedule-live.")


if __name__ == "__main__":
    main()
