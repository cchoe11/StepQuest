from flask import Blueprint, render_template

web_bp = Blueprint("web", __name__)

@web_bp.get("/profile.html")
def profile_page():
    return render_template("profile.html")

@web_bp.get("/journey.html")
def journey_page():
    return render_template("journey.html")

@web_bp.get("/leaderboard.html")
def leaderboard_page():
    return render_template("leaderboard.html")
