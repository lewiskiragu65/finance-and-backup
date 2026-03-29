from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from datetime import datetime

app = FastAPI()

# Mount static files
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

# ------------------------
# In-memory data storage
# ------------------------
users = {
    "admin": {"password": "admin123", "role": "admin", "email": "admin@example.com"}
}

transactions = []  # List of dicts: {"user": username, "description": "", "amount": float, "type": "", "date": datetime}

sessions = {}  # Simple session for demo: {session_token: username}

# ------------------------
# Helper functions
# ------------------------
def get_financials(username=None):
    """Calculate totals for dashboard"""
    total_income = sum(t["amount"] for t in transactions if t["type"] == "income" and (username is None or t["user"] == username))
    total_expense = sum(t["amount"] for t in transactions if t["type"] == "expense" and (username is None or t["user"] == username))
    balance = total_income - total_expense
    return total_income, total_expense, balance

# ------------------------
# Login Page
# ------------------------
@app.get("/", response_class=HTMLResponse)
@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request, "error": ""})

@app.post("/login")
async def login_post(request: Request, username: str = Form(...), password: str = Form(...)):
    user = users.get(username)
    if user and user["password"] == password:
        # Redirect with username param for demo session
        return RedirectResponse(f"/dashboard?user={username}", status_code=302)
    return templates.TemplateResponse("login.html", {"request": request, "error": "Invalid credentials!"})

# ------------------------
# Dashboard
# ------------------------
@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request, user: str = None):
    if not user or user not in users:
        return RedirectResponse("/login")
    
    username = user
    role = users[user]["role"]
    total_income, total_expense, balance = get_financials(username if role == "user" else None)
    
    # Filter transactions for display
    if role == "admin":
        user_transactions = transactions
    else:
        user_transactions = [t for t in transactions if t["user"] == username]
    
    return templates.TemplateResponse(
        "dashboard.html",
        {
            "request": request,
            "username": username,
            "role": role,
            "total_income": total_income,
            "total_expenses": total_expense,
            "balance": balance,
            "transactions": user_transactions
        }
    )

# ------------------------
# Add Transaction
# ------------------------
@app.post("/add-transaction")
async def add_transaction(
    request: Request,
    username: str = Form(...),
    description: str = Form(...),
    amount: float = Form(...),
    ttype: str = Form(...)
):
    if username not in users:
        return RedirectResponse("/login")
    transactions.append({
        "user": username,
        "description": description,
        "amount": amount,
        "type": ttype,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M")
    })
    return RedirectResponse(f"/dashboard?user={username}", status_code=302)

# ------------------------
# Create New User
# ------------------------
@app.get("/create-user", response_class=HTMLResponse)
async def create_user_page(request: Request):
    return templates.TemplateResponse("create_user.html", {"request": request, "error": ""})

@app.post("/create-user")
async def create_user_post(request: Request, username: str = Form(...), password: str = Form(...), email: str = Form(...)):
    if username in users:
        return templates.TemplateResponse("create_user.html", {"request": request, "error": "User already exists!"})
    users[username] = {"password": password, "role": "user", "email": email}
    return RedirectResponse("/login", status_code=302)

# ------------------------
# Forgot Password
# ------------------------
@app.get("/forgot-password", response_class=HTMLResponse)
async def forgot_password(request: Request):
    return templates.TemplateResponse("forgot_password.html", {"request": request})
