from fastapi import APIRouter, Request, Cookie
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from jose import jwt, JWTError
from app.firebase_client import get_transactions_for_user, get_items

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")
SECRET_KEY = "supersecretkey"

@router.get("/user/dashboard")
async def user_dashboard(request: Request, access_token: str = Cookie(None)):
    if not access_token:
        return RedirectResponse("/login")
    
    try:
        payload = jwt.decode(access_token, SECRET_KEY, algorithms=["HS256"])
        uid = payload["uid"]
    except JWTError:
        return RedirectResponse("/login")

    transactions = get_transactions_for_user(uid)
    items = get_items()
    total_income = sum(t["amount"] for t in transactions if t["amount"] > 0)
    total_expenses = sum(t["amount"] for t in transactions if t["amount"] < 0)
    balance = total_income + total_expenses

    return templates.TemplateResponse("user_dashboard.html", {
        "request": request,
        "transactions": transactions,
        "items": items,
        "total_income": total_income,
        "total_expenses": abs(total_expenses),
        "balance": balance
    })