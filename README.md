# MonthWise Splitter

A web app that takes a large chat export or text file, splits it by month and returns the parts as a ZIP.

## How it works

Upload a `.txt` file by dragging it onto the page. Lines that begin with a date in `MM/DD/YY` format are grouped by month, and lines without a date stay with the message above them.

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
