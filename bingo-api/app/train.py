import pandas as pd
from app.database import SessionLocal
from app.models import Match
from sklearn.model_selection import train_test_split
from xgboost import XGBClassifier
import joblib


def train_model():
    db = SessionLocal()

    # Retrieve all finished matches
    matches = db.query(Match).filter(Match.status == "finished").all()

    if not matches:
        print("❌  No finished matches found in the database.")
        return

    # Convert to DataFrame
    data = [
        {
            "home_team_id": m.home_team_id,
            "away_team_id": m.away_team_id,
            "match_date": m.match_date,
            "home_goals": m.home_goals,
            "away_goals": m.away_goals,
        }
        for m in matches
    ]
    df = pd.DataFrame(data)

    # Create basic feature: home_advantage (placeholder - could be Elo diff later)
    # For now, use a simple numeric feature based on match date (day of week)
    df["home_advantage"] = df["match_date"].dt.dayofweek  # 0=Mon, 6=Sun

    # Target: 1 if home team wins, 0 otherwise (draw or away win)
    df["target"] = (df["home_goals"] > df["away_goals"]).astype(int)

    print(f"📊  DataFrame shape: {df.shape}")
    print(f"   Home wins: {(df['target'] == 1).sum()}")
    print(f"   Draws/Away wins: {(df['target'] == 0).sum()}")

    # Prepare features and target
    X = df[["home_advantage"]]
    y = df["target"]

    # Split data (70% train, 30% test)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.3, random_state=42, stratify=y
    )

    print(f"📊  Train set: {X_train.shape[0]} samples")
    print(f"📊  Test set: {X_test.shape[0]} samples")

    # Initialize and train XGBClassifier
    model = XGBClassifier(
        n_estimators=10,
        max_depth=3,
        learning_rate=0.1,
        random_state=42,
        use_label_encoder=False,
    )

    print("⚙️  Training XGBoost model...")
    model.fit(X_train, y_train)

    # Evaluate on test set
    accuracy = model.score(X_test, y_test)
    print(f"📊  Test Accuracy: {accuracy:.4f}")

    # Save the trained model
    joblib.dump(model, "app/model.joblib")
    print("✅  Model saved to app/model.joblib")


if __name__ == "__main__":
    train_model()