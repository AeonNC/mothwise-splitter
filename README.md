# MonthWise Splitter

A web app that takes a large chat export or text file, splits it by month and returns the parts as a ZIP.

## How it works

Upload a `.txt` file by dragging it onto the page. Lines that start with a date are grouped by month, and lines without a date stay with the message above them.

- Reads day-first and month-first dates with 2 or 4 digit years, including `[bracketed]` timestamps. The order is detected from the file, and day-first is assumed when every date is ambiguous.
- Lines before the first date, or after an impossible date, are saved in `skipped_lines.txt`.
- Uploads are limited to 50 MB and deleted after the download is sent.

## Tech stack

Python, FastAPI, HTML, CSS, JavaScript, Docker

## Run it locally

```bash
git clone https://github.com/AeonNC/mothwise-splitter.git
cd mothwise-splitter
pip install -r requirements.txt
uvicorn main:app --reload
```

Then open http://localhost:8000.

Run the tests with `pip install pytest httpx` and then `pytest`.
