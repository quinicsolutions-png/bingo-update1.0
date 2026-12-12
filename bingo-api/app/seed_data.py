import random
from datetime import datetime, timedelta
from app.database import SessionLocal, engine, Base
from app.models import Team, Match

def seed_data():
    # 1. Create the tables in PostgreSQL if they don't exist
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        # 2. Check if data already exists
        if db.query(Team).first():
            print("Database already contains data. Exiting.")
            return

        print("Generating mock data...")

        # 3. Create Teams
        teams_data = [
            {"name": "Arsenal", "elo_rating": 1800.0},
            {"name": "Chelsea", "elo_rating": 1750.0},
            {"name": "Man City", "elo_rating": 1900.0},
            {"name": "Liverpool", "elo_rating": 1850.0}
        ]
        
        teams = []
        for data in teams_data:
            team = Team(**data)
            db.add(team)
            teams.append(team)
        db.commit() # Commit to generate IDs
        print("Added 4 teams.")

        # 4. Generate 20 historical finished matches
        for _ in range(20):
            home = random.choice(teams)
            away = random.choice([t for t in teams if t.id != home.id])
            
            days_ago = random.randint(1, 365)
            from datetime import timezone 
            match_date = datetime.now(timezone.utc) - timedelta(days=days_ago)
            
            match = Match(
                home_team_id=home.id,
                away_team_id=away.id,
                match_date=match_date,
                home_goals=random.randint(0, 3),
                away_goals=random.randint(0, 3),
                status="finished"
            )
            db.add(match)
            
        db.commit()
        print("Added 20 historical matches.")
        print("Database seeding complete!")

    except Exception as e:
        print(f"An error occurred: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_data()
