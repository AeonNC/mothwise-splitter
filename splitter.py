import os
import re
from datetime import date

# Matches "25/04/26, ...", "[25/04/2026, ..." and the same with month first.
LINE_DATE = re.compile(r"^[\u200e\ufeff]*\[?\s*(\d{1,2})/(\d{1,2})/(\d{4}|\d{2})(?!\d)")
SKIPPED_FILE = "skipped_lines.txt"


def detect_day_first(path):
    """Work out the date order from the whole file. Defaults to day first."""
    day_first = month_first = False
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            match = LINE_DATE.match(line)
            if match:
                a, b = int(match.group(1)), int(match.group(2))
                if a > 12 >= b:
                    day_first = True
                elif b > 12 >= a:
                    month_first = True
    return day_first or not month_first


def parse_date(match, day_first):
    a, b, year = (int(g) for g in match.groups())
    day, month = (a, b) if day_first else (b, a)
    try:
        return date(year + 2000 if year < 100 else year, month, day)
    except ValueError:
        return None


def split_by_month(input_file, output_dir):
    """Write one file per month. Returns the number of dated lines found."""
    os.makedirs(output_dir, exist_ok=True)
    day_first = detect_day_first(input_file)
    files, current, dated = {}, SKIPPED_FILE, 0
    try:
        with open(input_file, "r", encoding="utf-8", errors="replace") as f:
            for line in f:
                match = LINE_DATE.match(line)
                if match:
                    found = parse_date(match, day_first)
                    # An impossible date, and the lines after it, go to the skipped file
                    current = found.strftime("%Y-%m") + ".txt" if found else SKIPPED_FILE
                    dated += 1 if found else 0
                if current not in files:
                    files[current] = open(os.path.join(output_dir, current), "w", encoding="utf-8")
                files[current].write(line)
    finally:
        for handle in files.values():
            handle.close()
    return dated
