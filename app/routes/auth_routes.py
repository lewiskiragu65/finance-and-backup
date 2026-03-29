from fastapi import APIRouter, Request, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from ..jwt_utils import create_access_token

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

@router.get("/login")
async def login_get(request: Request):
    return templates.TemplateResponse("login.html", {"request": request, "error": ""})

@router.post("/login")
async def login_post(request: Request, username: str = Form(...), password: str = Form(...)):
    # simple check
    if username != "admin" or password != "123":
        return templates.TemplateResponse("login.html", {"request": request, "error": "Invalid username or password"})

    token = create_access_token({"sub": username, "role": "admin"})
    response = RedirectResponse("/admin_dashboard", status_code=303)
    response.set_cookie(key="access_token", value=token, httponly=True, samesite="lax")
    return response

@router.get("/logout")
async def logout():
    response = RedirectResponse("/login", status_code=303)
    response.delete_cookie("access_token")
    return response