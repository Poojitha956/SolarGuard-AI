
import os
import uuid
import time

from flask import (
    Blueprint,
    request,
    jsonify,
    current_app,
    send_from_directory,
    send_file,
    url_for
)

from flask_jwt_extended import jwt_required, get_jwt_identity

from PIL import Image, UnidentifiedImageError
from sqlalchemy import func

from app.extensions import db
from app.models import Prediction

from app.services.model_service import (
    predict_image,
    validate_solar_image,
    check_image_blur
)

from app.services.assessment_service import assess_severity
from app.services.gradcam_service import generate_gradcam
from app.services.report_service import create_prediction_report


prediction_bp = Blueprint("prediction", __name__)

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png"}


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower()
        in ALLOWED_EXTENSIONS
    )


# ==========================================
# 1. SOLAR PANEL IMAGE PREDICTION API
# ==========================================

@prediction_bp.route("/api/predict", methods=["POST"])
@jwt_required()
def predict():

    user_id = int(get_jwt_identity())

    if "image" not in request.files:
        return jsonify({
            "success": False,
            "message": "Please upload an image."
        }), 400

    file = request.files["image"]

    if file.filename == "":
        return jsonify({
            "success": False,
            "message": "No image selected."
        }), 400

    if not allowed_file(file.filename):
        return jsonify({
            "success": False,
            "message": "Only JPG, JPEG and PNG images are allowed."
        }), 400

    upload_folder = current_app.config["UPLOAD_FOLDER"]
    os.makedirs(upload_folder, exist_ok=True)

    extension = file.filename.rsplit(".", 1)[1].lower()
    image_filename = str(uuid.uuid4()) + "." + extension

    image_path = os.path.join(
        upload_folder,
        image_filename
    )

    total_start = time.perf_counter()
    timings = {}

    try:

        start = time.perf_counter()

        file.save(image_path)

        with Image.open(image_path) as image:
            image.verify()

        timings["Image saving and verification"] = (
            time.perf_counter() - start
        )

        # SOLAR PANEL IMAGE VALIDATION

        start = time.perf_counter()

        validation_status, solar_score = validate_solar_image(
            image_path
        )

        timings["Solar image validation"] = (
            time.perf_counter() - start
        )

        if validation_status == "rejected":

            os.remove(image_path)

            return jsonify({
                "success": False,
                "status": "rejected",
                "message": (
                    "This image does not appear to contain "
                    "a solar panel. Please upload a solar panel image."
                ),
                "solar_score": round(solar_score, 4)
            }), 422

        if validation_status == "uncertain":

            os.remove(image_path)

            return jsonify({
                "success": False,
                "status": "uncertain",
                "message": (
                    "We could not confidently identify a solar panel. "
                    "Please upload a clearer image."
                ),
                "solar_score": round(solar_score, 4)
            }), 422

        # IMAGE BLUR DETECTION

        start = time.perf_counter()

        image_valid, blur_score = check_image_blur(
            image_path
        )

        timings["Image blur detection"] = (
            time.perf_counter() - start
        )

        if not image_valid:

            os.remove(image_path)

            return jsonify({
                "success": False,
                "message": (
                    "Unable to assess image quality. "
                    "Please upload another image."
                )
            }), 400

        if blur_score < 10.0:

            os.remove(image_path)

            return jsonify({
                "success": False,
                "status": "blurry",
                "blur_score": round(blur_score, 2),
                "message": (
                    "This image is too blurry to analyze. "
                    "Please upload a clearer solar panel image."
                )
            }), 422

        # MOBILENETV2 PREDICTION

        start = time.perf_counter()

        predicted_class, confidence = predict_image(
            image_path
        )

        timings["MobileNetV2 prediction"] = (
            time.perf_counter() - start
        )

        # SEVERITY ASSESSMENT

        start = time.perf_counter()

        language = request.form.get("language", "en")

        if language not in ("en", "te"):
            language = "en"

        assessment = assess_severity(
            predicted_class,
            language
        )

        severity = assessment["severity"]
        recommendation = assessment["recommendation"]

        timings["Severity assessment"] = (
            time.perf_counter() - start
        )

        # GRAD-CAM GENERATION

        gradcam_filename = None

        start = time.perf_counter()

        try:

            gradcam_filename = generate_gradcam(
                image_path,
                predicted_class
            )

        except Exception:

            current_app.logger.exception(
                "Grad-CAM generation failed."
            )

        timings["Grad-CAM generation"] = (
            time.perf_counter() - start
        )

        # SAVE PREDICTION WITH USER ID

        database_start = time.perf_counter()

        prediction_record = Prediction(
            user_id=user_id,
            image_filename=image_filename,
            predicted_class=predicted_class,
            confidence=confidence,
            severity=severity,
            recommendation=recommendation
        )

        db.session.add(prediction_record)
        db.session.commit()

        timings["Database storage"] = (
            time.perf_counter() - database_start
        )

        timings["Total request processing"] = (
            time.perf_counter() - total_start
        )

        current_app.logger.info(
            "========== PREDICTION TIMING =========="
        )

        for operation, duration in timings.items():

            current_app.logger.info(
                "[TIMING] %s: %.2f seconds",
                operation,
                duration
            )

        current_app.logger.info(
            "======================================="
        )

        # IMAGE URLS

        image_url = url_for(
            "prediction.get_uploaded_file",
            filename=image_filename
        )

        gradcam_url = None

        if gradcam_filename:

            gradcam_url = url_for(
                "prediction.get_uploaded_file",
                filename=gradcam_filename
            )

        return jsonify({

            "success": True,
            "message": "Prediction completed successfully.",
            "prediction_id": prediction_record.id,
            "predicted_class": predicted_class,
            "confidence": round(confidence, 4),

            "confidence_percentage": round(
                confidence * 100, 2
            ),

            "solar_score": round(solar_score, 4),
            "severity": severity,
            "recommendation": recommendation,
            "image_filename": image_filename,
            "image_url": image_url,
            "gradcam_filename": gradcam_filename,
            "gradcam_url": gradcam_url

        }), 201

    except (UnidentifiedImageError, OSError):

        db.session.rollback()

        if os.path.exists(image_path):
            os.remove(image_path)

        return jsonify({
            "success": False,
            "message": "The uploaded file is not a valid image."
        }), 400

    except Exception:

        db.session.rollback()

        if os.path.exists(image_path):
            os.remove(image_path)

        current_app.logger.exception(
            "Image prediction failed."
        )

        return jsonify({
            "success": False,
            "message": "Prediction failed. Check the backend terminal."
        }), 500


# ==========================================
# 2. SECURE UPLOADED AND GRAD-CAM IMAGES
# ==========================================

@prediction_bp.route(
    "/api/uploads/<path:filename>",
    methods=["GET"]
)
@jwt_required()
def get_uploaded_file(filename):

    try:

        user_id = int(get_jwt_identity())

        # Validate filename.
        if (
            not filename
            or filename != os.path.basename(filename)
            or filename in (".", "..")
        ):
            return jsonify({
                "success": False,
                "message": "Invalid image filename."
            }), 400

        # Retrieve only this user's predictions.
        owned_predictions = Prediction.query.filter_by(
            user_id=user_id
        )

        # Check original uploaded image.
        prediction = owned_predictions.filter_by(
            image_filename=filename
        ).first()

        # Check Grad-CAM image using its original image filename.
        if prediction is None and filename.startswith("gradcam_"):

            original_filename = filename[len("gradcam_"):]

            original_name, extension = os.path.splitext(
                original_filename
            )

            if (
                extension.lower() in (".jpg", ".jpeg", ".png")
                and original_name
            ):

                prediction = owned_predictions.filter_by(
                    image_filename=original_filename
                ).first()

        # Deny access if image does not belong to this user.
        if prediction is None:

            return jsonify({
                "success": False,
                "message": "Image not found or access denied."
            }), 404

        upload_folder = current_app.config["UPLOAD_FOLDER"]

        image_path = os.path.join(
            upload_folder,
            filename
        )

        if not os.path.isfile(image_path):

            return jsonify({
                "success": False,
                "message": "Image file not found."
            }), 404

        return send_from_directory(
            upload_folder,
            filename
        )

    except Exception:

        current_app.logger.exception(
            "Could not retrieve uploaded image."
        )

        return jsonify({
            "success": False,
            "message": "Could not retrieve image."
        }), 500


# ==========================================
# 3. USER-SPECIFIC PREDICTION HISTORY
# ==========================================

@prediction_bp.route(
    "/api/history",
    methods=["GET"]
)
@jwt_required()
def get_prediction_history():

    try:

        user_id = int(get_jwt_identity())

        predictions = Prediction.query.filter_by(
            user_id=user_id
        ).order_by(
            Prediction.created_at.desc()
        ).limit(8).all()

        history = []

        for prediction in predictions:

            gradcam_filename = (
                "gradcam_"
                + os.path.splitext(
                    prediction.image_filename
                )[0]
                + ".jpg"
            )

            image_url = url_for(
                "prediction.get_uploaded_file",
                filename=prediction.image_filename
            )

            gradcam_url = None

            gradcam_path = os.path.join(
                current_app.config["UPLOAD_FOLDER"],
                gradcam_filename
            )

            if os.path.exists(gradcam_path):

                gradcam_url = url_for(
                    "prediction.get_uploaded_file",
                    filename=gradcam_filename
                )

            history.append({

                "id": prediction.id,
                "prediction_id": prediction.id,
                "image_filename": prediction.image_filename,
                "image_url": image_url,
                "predicted_class": prediction.predicted_class,

                "confidence": round(
                    prediction.confidence, 4
                ),

                "confidence_percentage": round(
                    prediction.confidence * 100, 2
                ),

                "severity": prediction.severity,
                "recommendation": prediction.recommendation,
                "gradcam_url": gradcam_url,

                "created_at": (
                    prediction.created_at.isoformat()
                    if prediction.created_at
                    else None
                )

            })

        return jsonify({

            "success": True,
            "total_predictions": len(history),
            "history": history

        }), 200

    except Exception:

        current_app.logger.exception(
            "Could not retrieve prediction history."
        )

        return jsonify({
            "success": False,
            "message": "Could not retrieve prediction history."
        }), 500


# ==========================================
# 4. USER-SPECIFIC DASHBOARD STATISTICS
# ==========================================

@prediction_bp.route(
    "/api/statistics",
    methods=["GET"]
)
@jwt_required()
def get_statistics():

    try:

        user_id = int(get_jwt_identity())

        user_predictions = Prediction.query.filter_by(
            user_id=user_id
        )

        total_predictions = user_predictions.count()

        clean_panels = user_predictions.filter_by(
            predicted_class="Clean"
        ).count()

        faulty_panels = total_predictions - clean_panels

        high_severity = user_predictions.filter_by(
            severity="High"
        ).count()

        medium_severity = user_predictions.filter_by(
            severity="Medium"
        ).count()

        low_severity = user_predictions.filter_by(
            severity="Low"
        ).count()

        categories = [
            "Bird-drop",
            "Clean",
            "Dusty",
            "Electrical-damage",
            "Physical-Damage",
            "Snow-Covered"
        ]

        category_counts = (
            db.session.query(
                Prediction.predicted_class,
                func.count(Prediction.id)
            )
            .filter(Prediction.user_id == user_id)
            .group_by(Prediction.predicted_class)
            .all()
        )

        category_lookup = dict(category_counts)

        fault_distribution = {
            category: category_lookup.get(category, 0)
            for category in categories
        }

        return jsonify({

            "success": True,
            "total_predictions": total_predictions,
            "clean_panels": clean_panels,
            "faulty_panels": faulty_panels,
            "high_severity": high_severity,
            "medium_severity": medium_severity,
            "low_severity": low_severity,
            "fault_distribution": fault_distribution

        }), 200

    except Exception:

        current_app.logger.exception(
            "Could not retrieve dashboard statistics."
        )

        return jsonify({
            "success": False,
            "message": "Could not retrieve dashboard statistics."
        }), 500


# ==========================================
# 5. USER-SPECIFIC PDF INSPECTION REPORT
# ==========================================

@prediction_bp.route(
    "/api/report/<int:prediction_id>",
    methods=["GET"]
)
@jwt_required()
def download_prediction_report(prediction_id):

    try:

        user_id = int(get_jwt_identity())

        prediction = Prediction.query.filter_by(
            id=prediction_id,
            user_id=user_id
        ).first()

        if prediction is None:

            return jsonify({
                "success": False,
                "message": "Prediction record not found."
            }), 404

        language = request.args.get("language", "en")

        if language not in ("en", "te"):
            language = "en"

        pdf_buffer = create_prediction_report(
            prediction,
            language
        )

        return send_file(

            pdf_buffer,
            mimetype="application/pdf",
            as_attachment=True,

            download_name=(
                f"SolarGuard_Inspection_{prediction_id}.pdf"
            )

        )

    except Exception:

        current_app.logger.exception(
            "PDF report generation failed."
        )

        return jsonify({
            "success": False,
            "message": "Could not generate the PDF report."
        }), 500
