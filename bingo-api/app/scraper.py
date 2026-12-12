import time
import requests
from datetime import datetime
from app.database import SessionLocal, engine, Base
from app.models import Team, Match

# YOU NEED A FREE API KEY FROM https://www.football-data.org/
# Put your key inside the quotes below.
API_KEY ="46b27b890e244231ac444171737d2c0c"

def fetch_and_store_matches():
    # Ensure tables exist
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    headers ={'X-Auth-Token':"46b27b890e244231ac444171737d2c0c"}
    # Fetching Premier League matches (competition code PL)
    url = 'https://api.football-data.org/v4/competitions/PL/matches?season=2023'
    
    print("Fetching data from API...")
    response = requests.get(url, headers=headers)
    
    if response.status_code != 200:
        print(f"Failed to fetch data. Status: {response.status_code}")
        print(response.text)
        return

    data = response.json()
    matches = data.get('matches', [])
    print(f"Found {len(matches)} matches. Saving to database...")

    added_count = 0
    for m in matches:
        # We only want finished matches
        if m['status'] != 'FINISHED':
            continue
            
        home_name = m['homeTeam']['name']
        away_name = m['awayTeam']['name']
        
        # 1. Handle Home Team
        home_team = db.query(Team).filter(Team.name == home_name).first()
        if not home_team:
            home_team = Team(name=home_name, elo_rating=1500.0)
            db.add(home_team)
            db.commit()
            db.refresh(home_team)
            
        # 2. Handle Away Team
        away_team = db.query(Team).filter(Team.name == away_name).first()
        if not away_team:
            away_team = Team(name=away_name, elo_rating=1500.0)
            db.add(away_team)
            db.commit()
            db.refresh(away_team)

        # 3. Check if match already exists (to prevent duplicates)
        match_date = datetime.strptime(m['utcDate'], "%Y-%m-%dT%H:%M:%SZ")
        existing_match = db.query(Match).filter(
            Match.home_team_id == home_team.id,
            Match.away_team_id == away_team.id,
            Match.match_date == match_date
        ).first()

        if not existing_match:
            new_match = Match(
                home_team_id=home_team.id,
                away_team_id=away_team.id,
                match_date=match_date,
                home_goals=m['score']['fullTime']['home'],
                away_goals=m['score']['fullTime']['away'],
                status="finished"
            )
            db.add(new_match)
            added_count += 1
            
            # Rate limiting (free tier allows 10 requests per minute)
            time.sleep(1) 
            
            if added_count % 10 == 0:
                db.commit()
                print(f"Saved {added_count} matches...")

    db.commit()
    print(f"Successfully added {added_count} historical matches to the database.")
    db.close()

if __name__ == "__main__":
    fetch_and_store_matches()
