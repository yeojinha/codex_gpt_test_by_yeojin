from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api import auth, leagues, tournaments, ui

app = FastAPI(title="Esports League Service", version="0.1.0")
app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.include_router(auth.router)
app.include_router(leagues.router)
app.include_router(tournaments.router)
app.include_router(ui.router)


@app.get("/health")
def health():
    return {"status": "ok"}
