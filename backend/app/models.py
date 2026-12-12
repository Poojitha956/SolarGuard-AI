
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

from app.extensions import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)

    # Match the existing database column
    name = db.Column("full_name", db.String(100), nullable=False)

    email = db.Column(db.String(120), unique=True, nullable=False, index=True)

    phone = db.Column(db.String(20), nullable=True)

    phone_number = db.Column(db.String(20), unique=True, nullable=True, index=True)

    address = db.Column(db.Text, nullable=True)

    role = db.Column(db.String(20), nullable=False, default="customer")

    password_hash = db.Column(db.String(255), nullable=False)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    predictions = db.relationship(
        "Prediction",
        back_populates="user",
        lazy=True
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Prediction(db.Model):
    __tablename__ = "predictions"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=True,
        index=True
    )

    image_filename = db.Column(db.String(255), nullable=False)

    predicted_class = db.Column(db.String(100), nullable=False)

    confidence = db.Column(db.Float, nullable=False)

    severity = db.Column(db.String(50))

    recommendation = db.Column(db.Text)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship("User", back_populates="predictions")
