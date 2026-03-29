from fastapi import APIRouter, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from ..jwt_utils import decode_access_token

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

@router.get("/admin_dashboard")
async def admin_dashboard(request: Request):
    token = request.cookies.get("access_token")
    if not token:
        return RedirectResponse("/login")
    try:
        payload = decode_access_token(token)
        username = payload.get("sub")
        role = payload.get("role")
    except:
        return RedirectResponse("/login")

    total_income = 5000
    total_expenses = 2000
    balance = total_income - total_expenses

    return templates.TemplateResponse(
        "admin_dashboard.html",
        {
            "request": request,
            "username": username,
            "total_income": total_income,
            "total_expenses": total_expenses,
            "balance": balance
        }
    )