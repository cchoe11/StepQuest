from datetime import date
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import relationship

STEPS_PER_MILE = 2000

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    avatar_url = db.Column(db.String(255), default="https://i.pravatar.cc/100")
    total_steps_life = db.Column(db.Integer, default=0)
    current_journey_id = db.Column(db.Integer, db.ForeignKey('journeys.id'), nullable=True)

    steplogs = relationship("StepLog", back_populates="user", cascade="all, delete-orphan")
    current_journey = relationship("Journey", back_populates="users", foreign_keys=[current_journey_id])

class StepLog(db.Model):
    __tablename__ = 'steplogs'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    steps_count = db.Column(db.Integer, nullable=False)
    date = db.Column(db.Date, default=date.today, index=True)

    user = relationship("User", back_populates="steplogs")

class Journey(db.Model):
    __tablename__ = 'journeys'
    id = db.Column(db.Integer, primary_key=True)
    start_city = db.Column(db.String(120), nullable=False)
    end_city = db.Column(db.String(120), nullable=False)
    total_distance_miles = db.Column(db.Float, nullable=False)
    group_progress_miles = db.Column(db.Float, default=0.0)
    status = db.Column(db.String(32), default="In Progress")

    users = relationship("User", back_populates="current_journey")

    @property
    def progress_pct(self):
        if self.total_distance_miles <= 0:
            return 0
        return min(100.0, (self.group_progress_miles / self.total_distance_miles) * 100.0)
