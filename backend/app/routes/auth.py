
import re

from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import (
    create_access_token,
    jwt_required,
    get_jwt_identity
)

from app.extensions import db
from app.models import User


auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


def normalize_phone(phone):
    phone = re.sub(r"[\s\-()]", "", phone)

    if phone.startswith("+91"):
        phone = phone[3:]
    elif phone.startswith("91") and len(phone) == 12:
        phone = phone[2:]

    if not re.fullmatch(r"[6-9]\d{9}", phone):
        return None

    return "+91" + phone


def user_response(user):
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "phone_number": user.phone_number
    }


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}

    name = data.get("name")
    email = data.get("email")
    phone_number = data.get("phone_number")
    password = data.get("password")

    if not all(
        isinstance(value, str)
        for value in (name, email, phone_number, password)
    ):
        return jsonify({
            "success": False,
            "message": "Name, email, phone number and password are required."
        }), 400

    name = name.strip()
    email = email.strip().lower()
    phone_number = normalize_phone(phone_number)

    if not name or not email or not phone_number or not password:
        return jsonify({
            "success": False,
            "message": "Please provide valid registration details."
        }), 400

    if len(name) > 100:
        return jsonify({
            "success": False,
            "message": "Name must be 100 characters or fewer."
        }), 400

    if len(email) > 120 or not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+",
        email
    ):
        return jsonify({
            "success": False,
            "message": "Please enter a valid email address."
        }), 400

    if len(password) < 8:
        return jsonify({
            "success": False,
            "message": "Password must contain at least 8 characters."
        }), 400

    try:
        existing_email = User.query.filter_by(email=email).first()

        if existing_email:
            return jsonify({
                "success": False,
                "message": "An account with this email already exists."
            }), 409

        existing_phone = User.query.filter_by(
            phone_number=phone_number
        ).first()

        if existing_phone:
            return jsonify({
                "success": False,
                "message": "An account with this phone number already exists."
            }), 409

        user = User(
            name=name,
            email=email,
            phone_number=phone_number,
            role="customer"
        )

        user.set_password(password)

        db.session.add(user)
        db.session.commit()

        return jsonify({
            "success": True,
            "message": "Registration successful.",
            "user": user_response(user)
        }), 201

    except Exception:
        db.session.rollback()

        current_app.logger.exception("User registration failed.")

        return jsonify({
            "success": False,
            "message": "Registration failed. Please try again."
        }), 500


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}

    identifier = data.get("identifier")
    password = data.get("password")

    if not isinstance(identifier, str) or not isinstance(password, str):
        return jsonify({
            "success": False,
            "message": "Email or phone number and password are required."
        }), 400

    identifier = identifier.strip()

    if not identifier or not password:
        return jsonify({
            "success": False,
            "message": "Email or phone number and password are required."
        }), 400

    try:
        if "@" in identifier:
            user = User.query.filter_by(
                email=identifier.lower()
            ).first()
        else:
            normalized_phone = normalize_phone(identifier)

            if not normalized_phone:
                return jsonify({
                    "success": False,
                    "message": "Please enter a valid email or Indian phone number."
                }), 400

            user = User.query.filter_by(
                phone_number=normalized_phone
            ).first()

            # Support older users who have a number in the phone column.
            if not user:
                user = User.query.filter_by(
                    phone=normalized_phone
                ).first()

        if not user or not user.check_password(password):
            return jsonify({
                "success": False,
                "message": "Invalid email/phone number or password."
            }), 401

        access_token = create_access_token(
            identity=str(user.id)
        )

        return jsonify({
            "success": True,
            "message": "Login successful.",
            "access_token": access_token,
            "user": user_response(user)
        }), 200

    except Exception:
        db.session.rollback()

        current_app.logger.exception("User login failed.")

        return jsonify({
            "success": False,
            "message": "Login failed. Please try again."
        }), 500


@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def get_current_user():
    try:
        user_id = int(get_jwt_identity())
        user = db.session.get(User, user_id)

        if not user:
            return jsonify({
                "success": False,
                "message": "User not found."
            }), 404

        return jsonify({
            "success": True,
            "user": user_response(user)
        }), 200

    except Exception:
        current_app.logger.exception(
            "Could not retrieve current user."
        )

        return jsonify({
            "success": False,
            "message": "Could not retrieve user information."
        }), 500
