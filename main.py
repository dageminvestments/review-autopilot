from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from database import engine, Base
import models
from routes import customers, reviews, settings
from routes import auth as auth_routes
from routes import onboarding, billing, webhook

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Review Autopilot SaaS")

app.include_router(auth_routes.router)
app.include_router(onboarding.router)
app.include_router(billing.router)
app.include_router(customers.router)
app.include_router(reviews.router)
app.include_router(settings.router)
app.include_router(webhook.router)

app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
def serve_landing():
    return FileResponse("static/landing.html")


@app.get("/login")
def serve_login():
    return FileResponse("static/login.html")


@app.get("/dashboard")
def serve_dashboard():
    return FileResponse("static/index.html")
