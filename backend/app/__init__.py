
import os
import time

from flask import Flask, jsonify
from flask_cors import CORS
from sqlalchemy import inspect, text

from app.extensions import db, jwt


def create_app():

    app = Flask(__name__)

    BASE_DIR = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..")
    )

    PROJECT_DIR = os.path.abspath(
        os.path.join(BASE_DIR, "..")
    )

    INSTANCE_DIR = os.path.join(BASE_DIR, "instance")
    UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
    MODEL_DIR = os.path.join(PROJECT_DIR, "ml_model")

    os.makedirs(INSTANCE_DIR, exist_ok=True)
    os.makedirs(UPLOAD_DIR, exist_ok=True)

    DATABASE_PATH = os.path.join(
        INSTANCE_DIR,
        "solar_guard.db"
    ).replace("\\", "/")

    app.config["SQLALCHEMY_DATABASE_URI"] = (
        "sqlite:///" + DATABASE_PATH
    )

    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    app.config["JWT_SECRET_KEY"] = os.environ.get(
        "JWT_SECRET_KEY",
        "development-secret-change-before-deployment"
    )

    app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024
    app.config["UPLOAD_FOLDER"] = UPLOAD_DIR

    app.config["MODEL_PATH"] = os.path.join(
        MODEL_DIR,
        "mobilenetv2_improved_best.keras"
    )

    app.config["CLASS_NAMES_PATH"] = os.path.join(
        MODEL_DIR,
        "class_names.txt"
    )

    app.config["SOLAR_VALIDATION_MODEL_PATH"] = os.path.join(
        MODEL_DIR,
        "solar_validation_best.keras"
    )

    # CORS configuration for React frontend.
    CORS(
        app,
        resources={
            r"/api/.*": {
                "origins": [
                    "http://localhost:5173",
                    "http://127.0.0.1:5173"
                ],
                "methods": [
                    "GET",
                    "POST",
                    "PUT",
                    "DELETE",
                    "OPTIONS"
                ],
                "allow_headers": [
                    "Content-Type",
                    "Authorization"
                ]
            }
        }
    )

    db.init_app(app)
    jwt.init_app(app)

    from app.routes.prediction import prediction_bp
    from app.routes.auth import auth_bp

    app.register_blueprint(prediction_bp)
    app.register_blueprint(auth_bp)

    @app.route("/", methods=["GET"])
    def home():

        return jsonify({
            "success": True,
            "message": "Welcome to SolarGuard AI Backend",
            "status": "Running"
        })

    with app.app_context():

        from app import models

        db.create_all()

        inspector = inspect(db.engine)
        existing_tables = inspector.get_table_names()

        # Safely add phone_number to existing users table.
        if "users" in existing_tables:

            user_columns = [
                column["name"]
                for column in inspector.get_columns("users")
            ]

            if "phone_number" not in user_columns:

                with db.engine.begin() as connection:

                    connection.execute(text(
                        "ALTER TABLE users "
                        "ADD COLUMN phone_number VARCHAR(20)"
                    ))

                print(
                    "[DATABASE] Added phone_number column "
                    "to users table."
                )

            # Ensure phone numbers are unique.
            with db.engine.begin() as connection:

                connection.execute(text(
                    "CREATE UNIQUE INDEX IF NOT EXISTS "
                    "ix_users_phone_number "
                    "ON users (phone_number)"
                ))

        # Safely add user_id to existing predictions table.
        if "predictions" in existing_tables:

            prediction_columns = [
                column["name"]
                for column in inspector.get_columns("predictions")
            ]

            if "user_id" not in prediction_columns:

                with db.engine.begin() as connection:

                    connection.execute(text(
                        "ALTER TABLE predictions "
                        "ADD COLUMN user_id INTEGER "
                        "REFERENCES users(id)"
                    ))

                print(
                    "[DATABASE] Added user_id column "
                    "to predictions table."
                )

        print(
            "\n========== SOLARGUARD AI MODEL INITIALIZATION =========="
        )

        from app.services.model_service import (
            load_model_files,
            load_validation_model
        )

        start = time.perf_counter()

        print("[STARTUP] Loading solar validation model...")

        load_validation_model()

        print(
            f"[STARTUP] Solar validation model ready: "
            f"{time.perf_counter() - start:.2f} seconds"
        )

        start = time.perf_counter()

        print("[STARTUP] Loading fault detection model...")

        load_model_files()

        print(
            f"[STARTUP] Fault detection model ready: "
            f"{time.perf_counter() - start:.2f} seconds"
        )

        print("[STARTUP] All AI models are ready.")

        print(
            "========================================================\n"
        )

    return app
