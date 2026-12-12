from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Team, Match


app = FastAPI()

# CORS middleware - allow all origins (for React frontend)
@app.middleware("http")
async def cors_middleware(request, call_next):
    """Allow all origins for development."""
    response = await call_next(request)
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
    return response


@app.get("/api/teams")
def get_teams(db: Session = Depends(get_db)):
    """Return all teams."""
    return db.query(Team).all()


@app.get("/api/matches")
def get_matches(db: Session = Depends(get_db)):
    """Return all matches."""
    return db.query(Match).all()