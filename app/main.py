from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from app.database import BASE_DIR
from app.routes.auth import router as auth_router
from app.routes.expenses import router as expenses_router
from app.routes.api import router as api_router
from app.seed import init_db
from app.templates import templates
from app.routes.etl import router as etl_router

app = FastAPI()
init_db()
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
app.include_router(auth_router)
app.include_router(expenses_router)
app.include_router(api_router)

app.include_router(etl_router)
@app.get("/", response_class=RedirectResponse)
def root():
    return RedirectResponse("/expenses", status_code=302)

@app.exception_handler(401)
def not_logged_in(request: Request, exc: HTTPException):
    if request.url.path.startswith("/api/"):
        return JSONResponse({"detail": exc.detail}, status_code=401)
    response = RedirectResponse("/login", status_code=302)
    response.delete_cookie("session_id")
    return response

@app.exception_handler(403)
def forbidden(request: Request, exc: HTTPException):
    if request.url.path.startswith("/api/"):
        return JSONResponse({"detail": exc.detail}, status_code=403)
    return templates.TemplateResponse(request, "403.html", {"user": None}, status_code=403)
