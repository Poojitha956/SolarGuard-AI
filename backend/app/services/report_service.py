
import os
from io import BytesIO
from xml.sax.saxutils import escape

from flask import current_app
from app.services.assessment_service import assess_severity
from PIL import Image as PILImage

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image
)


def get_report_fonts(language):

    if language == "en":

        fonts_folder = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "fonts"
        )

        regular_path = os.path.join(
            fonts_folder,
            "Inter_18pt-Regular.ttf"
        )

        bold_path = os.path.join(
            fonts_folder,
            "Inter_18pt-Bold.ttf"
        )

        if not os.path.exists(regular_path):
            raise RuntimeError(
                f"Inter regular font not found: {regular_path}"
            )

        if not os.path.exists(bold_path):
            raise RuntimeError(
                f"Inter bold font not found: {bold_path}"
            )

        if "InterRegular" not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(
                TTFont("InterRegular", regular_path)
            )

        if "InterBold" not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(
                TTFont("InterBold", bold_path)
            )

        return "InterRegular", "InterBold"

    telugu_path = r"C:\Windows\Fonts\Nirmala.ttc"

    if not os.path.exists(telugu_path):
        raise RuntimeError(
            "Nirmala UI Telugu font not found."
        )

    if "NirmalaUI" not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(
            TTFont(
                "NirmalaUI",
                telugu_path,
                subfontIndex=0
            )
        )

    return "NirmalaUI", "NirmalaUI"


def create_report_image(image_path):

    if not os.path.exists(image_path):
        return None

    with PILImage.open(image_path) as img:
        width, height = img.size

    max_width = 3.1 * inch
    max_height = 2.2 * inch

    scale = min(
        max_width / width,
        max_height / height
    )

    return Image(
        image_path,
        width=width * scale,
        height=height * scale
    )


def create_prediction_report(prediction, language="en"):

    if language not in ("en", "te"):
        language = "en"

    assessment = assess_severity(
        prediction.predicted_class,
        language
    )

    recommendation_text = (
        assessment.get("recommendation")
        or prediction.recommendation
        or "Not available"
    )

    font_regular, font_bold = get_report_fonts(language)

    if language == "te":

        labels = {
            "report": "సోలార్ ప్యానెల్ తనిఖీ నివేదిక",
            "inspection_id": "తనిఖీ ID",
            "inspection_date": "తనిఖీ తేదీ",
            "condition": "అంచనా వేసిన పరిస్థితి",
            "confidence": "నమ్మక స్థాయి",
            "severity": "తీవ్రత",
            "not_available": "అందుబాటులో లేదు",
            "recommendation": "నిర్వహణ సూచన",
            "images": "తనిఖీ చిత్రాలు",
            "original_unavailable": "అసలు చిత్రం అందుబాటులో లేదు",
            "gradcam_unavailable": "Grad-CAM చిత్రం అందుబాటులో లేదు",
            "image_caption": "ఎడమ: అసలు చిత్రం | కుడి: Grad-CAM వివరణ",
            "disclaimer": (
                "గమనిక: ఈ నివేదికలో AI రూపొందించిన దృశ్య అంచనా "
                "ఉంది. ఈ అంచనా మరియు Grad-CAM వివరణ అర్హత "
                "కలిగిన సోలార్ టెక్నీషియన్ చేసే ప్రత్యక్ష తనిఖీకి "
                "ప్రత్యామ్నాయం కాదు."
            )
        }

        condition_names = {
            "Bird-drop": "పక్షుల విసర్జన",
            "Clean": "శుభ్రమైనది",
            "Dusty": "దుమ్ముతో కూడినది",
            "Electrical-damage": "విద్యుత్ నష్టం",
            "Physical-Damage": "భౌతిక నష్టం",
            "Snow-Covered": "మంచుతో కప్పబడినది"
        }

        severity_names = {
            "Low": "తక్కువ",
            "Medium": "మధ్యస్థం",
            "High": "అధికం"
        }

    else:

        labels = {
            "report": "Solar Panel Inspection Report",
            "inspection_id": "Inspection ID",
            "inspection_date": "Inspection Date",
            "condition": "Predicted Condition",
            "confidence": "Confidence",
            "severity": "Severity",
            "not_available": "Not available",
            "recommendation": "Maintenance Recommendation",
            "images": "Inspection Images",
            "original_unavailable": "Original image unavailable",
            "gradcam_unavailable": "Grad-CAM image unavailable",
            "image_caption": (
                "Left: Original image | Right: Grad-CAM visualization"
            ),
            "disclaimer": (
                "Note: This report contains an AI-generated visual "
                "assessment. The prediction and Grad-CAM visualization "
                "are not a substitute for physical inspection by a "
                "qualified solar technician."
            )
        }

        condition_names = {
            "Bird-drop": "Bird-drop",
            "Clean": "Clean",
            "Dusty": "Dusty",
            "Electrical-damage": "Electrical-damage",
            "Physical-Damage": "Physical-Damage",
            "Snow-Covered": "Snow-Covered"
        }

        severity_names = {
            "Low": "Low",
            "Medium": "Medium",
            "High": "High"
        }

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontName=font_bold,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#174A35"),
        fontSize=20,
        spaceAfter=20
    )

    subtitle_style = ParagraphStyle(
        "ReportSubtitle",
        parent=styles["Heading2"],
        fontName=font_bold,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#174A35")
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontName=font_bold,
        textColor=colors.HexColor("#174A35"),
        spaceBefore=12,
        spaceAfter=8
    )

    body_style = ParagraphStyle(
        "ReportBody",
        parent=styles["BodyText"],
        fontName=font_regular,
        fontSize=10,
        leading=18
    )

    italic_style = ParagraphStyle(
        "ReportItalic",
        parent=styles["Italic"],
        fontName=font_regular,
        fontSize=9,
        leading=16
    )

    story = []

    story.append(
        Paragraph(
            "SolarGuard AI",
            title_style
        )
    )

    story.append(
        Paragraph(
            escape(labels["report"]),
            subtitle_style
        )
    )

    story.append(Spacer(1, 12))

    date_text = (
        prediction.created_at.strftime("%d-%m-%Y %H:%M:%S")
        if prediction.created_at
        else labels["not_available"]
    )

    predicted_class = prediction.predicted_class or ""

    condition_text = condition_names.get(
        predicted_class,
        predicted_class or labels["not_available"]
    )

    severity_text = prediction.severity or ""

    severity_text = severity_names.get(
        severity_text,
        severity_text or labels["not_available"]
    )

    confidence_text = (
        f"{prediction.confidence * 100:.2f}%"
        if prediction.confidence is not None
        else labels["not_available"]
    )

    details = [
        [labels["inspection_id"], str(prediction.id)],
        [labels["inspection_date"], date_text],
        [labels["condition"], condition_text],
        [labels["confidence"], confidence_text],
        [labels["severity"], severity_text]
    ]

    details_table = Table(
        [
            [
                Paragraph(escape(str(row[0])), body_style),
                Paragraph(escape(str(row[1])), body_style)
            ]
            for row in details
        ],
        colWidths=[150, 330]
    )

    details_table.setStyle(
        TableStyle([
            (
                "BACKGROUND",
                (0, 0),
                (0, -1),
                colors.HexColor("#E8F1EC")
            ),
            (
                "TEXTCOLOR",
                (0, 0),
                (-1, -1),
                colors.HexColor("#222222")
            ),
            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.5,
                colors.grey
            ),
            (
                "FONTNAME",
                (0, 0),
                (-1, -1),
                font_regular
            ),
            (
                "FONTSIZE",
                (0, 0),
                (-1, -1),
                10
            ),
            (
                "PADDING",
                (0, 0),
                (-1, -1),
                9
            ),
            (
                "VALIGN",
                (0, 0),
                (-1, -1),
                "MIDDLE"
            )
        ])
    )

    story.append(details_table)

    story.append(
        Paragraph(
            escape(labels["recommendation"]),
            heading_style
        )
    )

    recommendation = escape(
        recommendation_text or labels["not_available"]
    )

    story.append(
        Paragraph(
            recommendation,
            body_style
        )
    )

    upload_folder = current_app.config["UPLOAD_FOLDER"]

    original_path = os.path.join(
        upload_folder,
        prediction.image_filename
    )

    gradcam_filename = (
        "gradcam_"
        + os.path.splitext(prediction.image_filename)[0]
        + ".jpg"
    )

    gradcam_path = os.path.join(
        upload_folder,
        gradcam_filename
    )

    original_image = create_report_image(original_path)

    gradcam_image = create_report_image(gradcam_path)

    if original_image or gradcam_image:

        story.append(
            Paragraph(
                escape(labels["images"]),
                heading_style
            )
        )

        image_row = [
            original_image or Paragraph(
                escape(labels["original_unavailable"]),
                body_style
            ),
            gradcam_image or Paragraph(
                escape(labels["gradcam_unavailable"]),
                body_style
            )
        ]

        image_table = Table(
            [image_row],
            colWidths=[250, 250]
        )

        image_table.setStyle(
            TableStyle([
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("BOX", (0, 0), (-1, -1), 0.5, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 8)
            ])
        )

        story.append(image_table)

        story.append(Spacer(1, 8))

        story.append(
            Paragraph(
                escape(labels["image_caption"]),
                italic_style
            )
        )

    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            escape(labels["disclaimer"]),
            italic_style
        )
    )

    document.build(story)

    buffer.seek(0)

    return buffer
