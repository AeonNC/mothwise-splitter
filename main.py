import os
import shutil
import tempfile
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, HTMLResponse
from starlette.background import BackgroundTask

from splitter import split_by_month

MAX_BYTES = 50 * 1024 * 1024
TEMPLATE = Path(__file__).parent / "templates" / "index.html"

app = FastAPI()


@app.get("/", response_class=HTMLResponse)
def home():
    return TEMPLATE.read_text(encoding="utf-8")


@app.post("/upload/")
def upload(file: UploadFile = File(...)):
    if not (file.filename or "").lower().endswith(".txt"):
        raise HTTPException(status_code=400, detail="Only TXT files are supported.")

    # A separate folder per request, deleted once the download has been sent
    work = tempfile.mkdtemp(prefix="monthwise_")
    try:
        input_path = os.path.join(work, "input.txt")
        size = 0
        with open(input_path, "wb") as buffer:
            while chunk := file.file.read(1024 * 1024):
                size += len(chunk)
                if size > MAX_BYTES:
                    raise HTTPException(status_code=413, detail="File is larger than 50 MB.")
                buffer.write(chunk)

        output_dir = os.path.join(work, "output")
        if not split_by_month(input_path, output_dir):
            raise HTTPException(status_code=400, detail="No dated lines found in this file.")
        zip_path = shutil.make_archive(output_dir, "zip", output_dir)
    except BaseException:
        shutil.rmtree(work, ignore_errors=True)
        raise

    return FileResponse(
        zip_path,
        filename="month_wise_output.zip",
        media_type="application/zip",
        background=BackgroundTask(shutil.rmtree, work, ignore_errors=True),
    )
