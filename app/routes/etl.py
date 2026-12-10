from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, Depends, Form, Request, UploadFile
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.db_api import get_etl_runs
from app.dependencies import require_role
from app.etl import UPLOAD_DIR, list_sources, resolve_source, run_etl
from app.models.users import User
from app.templates import templates

router = APIRouter()
MAX_FILE_SIZE = 2 * 1024 * 1024


@router.get("/etl", response_class=HTMLResponse)
def etl_page(
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(require_role("admin")),
    msg: str | None = None,
    error: str | None = None,
    run_id: int | None = None,
):
    runs = get_etl_runs(db)
    return templates.TemplateResponse(
        request=request,
        name="etl.html",
        context={
            "runs": runs,
            "msg": msg,
            "error": error,
            "last_run_id": run_id,
            "user": user,
            "sources": list_sources(),
        },
    )


@router.post("/etl/upload", response_class=RedirectResponse)
def upload_file(
    file: UploadFile,
    user: User = Depends(require_role("admin")),
):
    if not file.filename:
        return RedirectResponse("/etl?error=nofile", status_code=302)
    if not file.filename.lower().endswith(".csv"):
        return RedirectResponse("/etl?error=notcsv", status_code=302)

    safe_name = Path(file.filename).name.replace(" ", "_")
    payload = file.file.read(MAX_FILE_SIZE + 1)
    if len(payload) > MAX_FILE_SIZE:
        return RedirectResponse("/etl?error=big", status_code=302)

    stamp = datetime.now().strftime("%Y%m%d%H%M%S")
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    (UPLOAD_DIR / f"{stamp}_{safe_name}").write_bytes(payload)
    return RedirectResponse("/etl?msg=uploaded", status_code=302)


@router.post("/etl/run", response_class=RedirectResponse)
def etl_run(
    db: Session = Depends(get_db),
    user: User = Depends(require_role("admin")),
    source: str = Form("sample"),
):
    run = run_etl(db, resolve_source(source), user.id)
    return RedirectResponse(f"/etl?msg={run.status}&run_id={run.id}", status_code=302)