from datetime import date
from flask import Flask, jsonify, request
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
from flask_migrate import Migrate
from models import db, User, StepLog, Journey, STEPS_PER_MILE
from config import Config

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    JWTManager(app)
    Migrate(app, db)

    with app.app_context():
        db.create_all()
        seed_data()

    register_routes(app)
    return app

def seed_data():
    if Journey.query.count() == 0:
        j = Journey(
            start_city="New York City",
            end_city="Los Angeles",
            total_distance_miles=2789.0,
            group_progress_miles=0.0,
            status="In Progress",
        )
        db.session.add(j)
        db.session.commit()

def steps_to_miles(steps:int) -> float:
    return round(steps / STEPS_PER_MILE, 3)

def register_routes(app: Flask):
    @app.get("/")
    def health():
        return jsonify({"ok": True, "service": "stepquest-backend"})

    @app.post("/api/register")
    def register():
        data = request.get_json(force=True)
        username = (data.get("username") or "").strip()
        password = data.get("password") or ""
        if not username or not password:
            return jsonify({"error": "username and password required"}), 400
        if User.query.filter_by(username=username).first():
            return jsonify({"error": "username already taken"}), 409

        default_journey = Journey.query.first()
        user = User(
            username=username,
            password_hash=generate_password_hash(password),
            current_journey_id=default_journey.id if default_journey else None,
        )
        db.session.add(user)
        db.session.commit()
        return jsonify({"message": "registered"}), 201

    @app.post("/api/login")
    def login():
        data = request.get_json(force=True)
        username = data.get("username")
        password = data.get("password")
        user = User.query.filter_by(username=username).first()
        if not user or not check_password_hash(user.password_hash, password):
            return jsonify({"error": "invalid credentials"}), 401
        token = create_access_token(identity=str(user.id))
        return jsonify({"token": token, "user_id": user.id})

    @app.get("/api/user/profile")
    @jwt_required()
    def user_profile():
        uid = int(get_jwt_identity())
        user = User.query.get_or_404(uid)
        journey = Journey.query.get(user.current_journey_id) if user.current_journey_id else None
        badges = badge_names(user.total_steps_life)
        return jsonify({
            "username": user.username,
            "avatar_url": user.avatar_url,
            "total_steps_life": user.total_steps_life,
            "current_journey": {
                "id": journey.id,
                "start_city": journey.start_city,
                "end_city": journey.end_city,
                "total_distance_miles": journey.total_distance_miles,
                "group_progress_miles": journey.group_progress_miles,
                "status": journey.status,
                "progress_pct": journey.progress_pct,
            } if journey else None,
            "badges": badges,
        })

    @app.post("/api/steps/sync")
    @jwt_required()
    def steps_sync():
        uid = int(get_jwt_identity())
        data = request.get_json(force=True)
        steps = int(data.get("steps_count", 0))
        if steps <= 0:
            return jsonify({"error": "steps_count must be > 0"}), 400

        # Upsert today's StepLog: replace existing count for today's date (MVP simple upsert)
        existing = StepLog.query.filter_by(user_id=uid, date=date.today()).first()
        delta = steps
        if existing:
            delta = steps - existing.steps_count
            existing.steps_count = steps
        else:
            db.session.add(StepLog(user_id=uid, steps_count=steps, date=date.today()))

        user = User.query.get_or_404(uid)
        user.total_steps_life += max(0, delta)

        if user.current_journey_id and delta > 0:
            journey = Journey.query.get(user.current_journey_id)
            journey.group_progress_miles += steps_to_miles(max(0, delta))

        db.session.commit()
        return jsonify({"message": "synced", "steps": steps})

    @app.get("/api/journeys")
    def list_journeys():
        journeys = Journey.query.all()
        return jsonify([{
            "id": j.id,
            "start_city": j.start_city,
            "end_city": j.end_city,
            "total_distance_miles": j.total_distance_miles,
            "group_progress_miles": j.group_progress_miles,
            "status": j.status,
            "progress_pct": j.progress_pct,
        } for j in journeys])

    @app.get("/api/progress/<int:journey_id>")
    @jwt_required()
    def progress(journey_id: int):
        j = Journey.query.get_or_404(journey_id)
        uid = int(get_jwt_identity())
        user = User.query.get_or_404(uid)
        miles_personal = steps_to_miles(user.total_steps_life)
        return jsonify({
            "journey": {
                "id": j.id,
                "start_city": j.start_city,
                "end_city": j.end_city,
                "total_distance_miles": j.total_distance_miles,
                "group_progress_miles": j.group_progress_miles,
                "status": j.status,
                "progress_pct": j.progress_pct,
            },
            "individual_miles_lifetime": miles_personal,
        })

    @app.get("/api/leaderboard")
    def leaderboard():
        tf = (request.args.get("timeframe") or "day").lower()
        if tf not in {"day", "month", "all"}:
            tf = "day"

        results = []
        if tf == "all":
            rows = (
                db.session.query(User.username, User.avatar_url, User.total_steps_life)
                .order_by(User.total_steps_life.desc())
                .limit(50)
                .all()
            )
            for r in rows:
                results.append({
                    "username": r[0],
                    "avatar_url": r[1],
                    "steps": r[2],
                })
        else:
            today = date.today()
            if tf == "day":
                start = today
            else:
                start = today.replace(day=1)
            rows = (
                db.session.query(User.username, User.avatar_url, db.func.sum(StepLog.steps_count))
                .join(StepLog, StepLog.user_id == User.id)
                .filter(StepLog.date >= start)
                .group_by(User.id)
                .order_by(db.func.sum(StepLog.steps_count).desc())
                .limit(50)
                .all()
            )
            for r in rows:
                results.append({"username": r[0], "avatar_url": r[1], "steps": int(r[2] or 0)})

        for i, item in enumerate(results, start=1):
            item["rank"] = i
        return jsonify(results)

BADGE_MILESTONES = [10000, 50000, 100000, 250000, 500000, 1000000]

def badge_names(total_steps:int):
    names = []
    for m in BADGE_MILESTONES:
        if total_steps >= m:
            names.append(f"{m:,} Steps")
    return names

if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=5000, debug=True)
