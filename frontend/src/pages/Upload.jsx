
import { useEffect, useState } from "react";

import {
  UploadCloud,
  Image,
  LoaderCircle,
  AlertCircle,
  CheckCircle,
  ShieldAlert,
  Sparkles,
  X,
  FileImage,
  ScanSearch,
  ShieldCheck
} from "lucide-react";

import { useLanguage } from "../context/LanguageContext";
import api from "../api";

function UploadPage() {
  const { language, t } = useLanguage();

  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [gradcamImage, setGradcamImage] = useState("");

  // Create a local preview of the selected image.
  useEffect(() => {
    if (!file) {
      setPreview("");
      return;
    }

    const imageUrl = URL.createObjectURL(file);
    setPreview(imageUrl);

    return () => URL.revokeObjectURL(imageUrl);
  }, [file]);

  // Load Grad-CAM image using authenticated API.
  useEffect(() => {
    let active = true;
    let objectUrl = "";

    const loadGradcam = async () => {
      if (!result?.gradcam_url) {
        setGradcamImage("");
        return;
      }

      try {
        const response = await api.get(result.gradcam_url, {
          responseType: "blob"
        });

        objectUrl = URL.createObjectURL(response.data);

        if (active) {
          setGradcamImage(objectUrl);
        }
      } catch (err) {
        if (active) {
          setGradcamImage("");
        }
      }
    };

    loadGradcam();

    return () => {
      active = false;

      if (objectUrl) {
        URL.revokeObjectURL(objectUrl);
      }
    };
  }, [result?.gradcam_url]);

  const translateError = (message) => {
    const errors = {
      "Please select a JPG, JPEG or PNG image.": "selectImageError",
      "Image size must be less than 10 MB.": "fileSizeError",
      "Please select a solar panel image first.": "selectSolarImage",
      "Prediction failed.": "predictionFailed",
      "Unable to connect to the Flask server. Please check that your backend is running.": "connectionError",

      "This image does not appear to contain a solar panel. Please upload a solar panel image.":
        language === "te"
          ? "ఈ చిత్రంలో సోలార్ ప్యానెల్ కనిపించడం లేదు. దయచేసి సోలార్ ప్యానెల్ చిత్రాన్ని అప్‌లోడ్ చేయండి."
          : "This image does not appear to contain a solar panel. Please upload a solar panel image.",

      "This image is too blurry to analyze. Please upload a clearer solar panel image.":
        language === "te"
          ? "ఈ చిత్రం చాలా అస్పష్టంగా ఉంది. దయచేసి స్పష్టమైన సోలార్ ప్యానెల్ చిత్రాన్ని అప్‌లోడ్ చేయండి."
          : "This image is too blurry to analyze. Please upload a clearer solar panel image.",

      "Unable to assess image quality. Please upload another image.":
        language === "te"
          ? "చిత్ర నాణ్యతను అంచనా వేయలేకపోయాము. దయచేసి మరో చిత్రాన్ని అప్‌లోడ్ చేయండి."
          : "Unable to assess image quality. Please upload another image."
    };

    return errors[message]
      ? (
          errors[message].startsWith("select") ||
          errors[message].startsWith("file") ||
          errors[message].startsWith("prediction") ||
          errors[message].startsWith("connection")
        )
        ? t(errors[message])
        : errors[message]
      : message;
  };

  const getConditionLabel = (condition) => {
    if (language !== "te") return condition;

    const conditions = {
      Clean: "శుభ్రమైనది",
      Dusty: "దుమ్ముతో కూడినది",
      "Bird-drop": "పక్షి రెట్టలు",
      "Snow-Covered": "మంచుతో కప్పబడినది",
      "Physical-Damage": "భౌతిక నష్టం",
      "Electrical-damage": "విద్యుత్ నష్టం"
    };

    return conditions[condition] || condition;
  };

  const getSeverityLabel = (severity) => {
    if (!severity) return t("notAvailable");
    return t(severity.toLowerCase()) || severity;
  };

  // Handle image selection and validation.
  const handleFileChange = (event) => {
    const selectedFile = event.target.files?.[0];

    setError("");
    setResult(null);
    setGradcamImage("");

    if (!selectedFile) return;

    const allowedTypes = ["image/jpeg", "image/png"];

    if (!allowedTypes.includes(selectedFile.type)) {
      setError(t("selectImageError"));
      setFile(null);
      return;
    }

    if (selectedFile.size > 10 * 1024 * 1024) {
      setError(t("fileSizeError"));
      setFile(null);
      return;
    }

    setFile(selectedFile);
  };

  // Upload image with the logged-in user's JWT token.
  const handleUpload = async () => {
    if (!file) {
      setError(t("selectSolarImage"));
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);
    setGradcamImage("");

    const formData = new FormData();

    formData.append("image", file);
    formData.append("language", language);

    try {
      const response = await api.post(
        "/api/predict",
        formData
      );

      if (response.data.success) {
        setResult(response.data);
      } else {
        setError(
          translateError(response.data.message || "Prediction failed.")
        );
      }
    } catch (err) {
      setError(
        translateError(
          err.response?.data?.message ||
          "Unable to connect to the Flask server. Please check that your backend is running."
        )
      );
    } finally {
      setLoading(false);
    }
  };

  const handleRemove = () => {
    setFile(null);
    setResult(null);
    setError("");
    setGradcamImage("");

    const input = document.getElementById("solar-image");
    if (input) input.value = "";
  };

  const severityColor = (severity) => {
    if (severity === "High") return "#dc2626";
    if (severity === "Medium") return "#d97706";
    return "#16834b";
  };

  return (
    <div className="upload-page">

      <div className="upload-heading">
        <div>
          <span className="upload-eyebrow">
            <Sparkles size={15} />
            SolarGuard AI Analysis
          </span>

          <h1>{t("uploadTitle")}</h1>
          <p>{t("uploadDescriptionPage")}</p>
        </div>

        <div className="upload-heading-icon">
          <ScanSearch size={30} />
        </div>
      </div>

      <div className="upload-layout">

        <div className="upload-main-card">

          <div className="upload-card-heading">
            <div className="upload-card-icon">
              <UploadCloud size={25} />
            </div>

            <div>
              <h2>{t("selectImage")}</h2>
              <p>{t("supportedFormats")}</p>
            </div>
          </div>

          <label
            htmlFor="solar-image"
            className={`upload-dropzone ${preview ? "has-image" : ""}`}
          >
            <div className="upload-dropzone-icon">
              <Image size={34} />
            </div>

            <h3>{t("chooseImage")}</h3>

            <p>{t("selectFromComputer")}</p>

            <span className="upload-browse-button">
              <FileImage size={17} />
              {language === "te" ? "చిత్రాన్ని ఎంచుకోండి" : "Browse Image"}
            </span>

            <span className="upload-file-info">
              JPG, JPEG, PNG · Maximum 10 MB
            </span>

            <input
              id="solar-image"
              type="file"
              accept="image/jpeg,image/png"
              onChange={handleFileChange}
              hidden
            />
          </label>

          {preview && (
            <div className="upload-preview-section">

              <div className="upload-preview-heading">
                <div>
                  <h3>{t("selectedImage")}</h3>
                  <p>
                    {language === "te"
                      ? "విశ్లేషణ కోసం ఎంచుకున్న చిత్రం"
                      : "Image selected for analysis"}
                  </p>
                </div>

                <button
                  type="button"
                  onClick={handleRemove}
                  className="upload-remove-button"
                >
                  <X size={16} />
                  {t("remove")}
                </button>
              </div>

              <div className="upload-preview-image">
                <img src={preview} alt="Selected solar panel" />
              </div>

              <div className="upload-file-name">
                <FileImage size={17} />
                <span>{file?.name}</span>
              </div>

            </div>
          )}

          {error && (
            <div className="upload-error">
              <AlertCircle size={20} />
              <span>{error}</span>
            </div>
          )}

          <button
            type="button"
            onClick={handleUpload}
            disabled={!file || loading}
            className="upload-analyze-button"
          >
            {loading ? (
              <>
                <LoaderCircle className="upload-spinner" size={20} />
                {t("analyzing")}
              </>
            ) : (
              <>
                <Sparkles size={19} />
                {t("analyze")}
              </>
            )}
          </button>

          <div className="upload-security-note">
            <ShieldCheck size={17} />
            <span>
              {language === "te"
                ? "AI ఆధారిత సోలార్ ప్యానెల్ విశ్లేషణ"
                : "AI-powered solar panel image analysis"}
            </span>
          </div>

        </div>

        <div className="upload-info-column">

          <div className="upload-info-card">
            <div className="upload-info-icon">
              <ShieldCheck size={23} />
            </div>

            <h3>
              {language === "te"
                ? "చిత్ర ధృవీకరణ"
                : "Image Validation"}
            </h3>

            <p>
              {language === "te"
                ? "విశ్లేషణకు ముందు చిత్రం సోలార్ ప్యానెల్‌కు సంబంధించినదా మరియు స్పష్టంగా ఉందా అని తనిఖీ చేస్తుంది."
                : "The system checks whether the image contains a solar panel and is clear enough for analysis."}
            </p>
          </div>

          <div className="upload-info-card">
            <div className="upload-info-icon">
              <Sparkles size={23} />
            </div>

            <h3>
              {language === "te"
                ? "AI లోప గుర్తింపు"
                : "AI Fault Detection"}
            </h3>

            <p>
              {language === "te"
                ? "MobileNetV2 మోడల్ ఉపయోగించి సోలార్ ప్యానెల్ పరిస్థితిని గుర్తిస్తుంది."
                : "MobileNetV2 analyzes the image to identify the solar panel condition."}
            </p>
          </div>

          <div className="upload-info-card">
            <div className="upload-info-icon">
              <ShieldAlert size={23} />
            </div>

            <h3>
              {language === "te"
                ? "నిర్వహణ సూచనలు"
                : "Maintenance Guidance"}
            </h3>

            <p>
              {language === "te"
                ? "గుర్తించిన పరిస్థితి మరియు తీవ్రత ఆధారంగా నిర్వహణ సూచనలను అందిస్తుంది."
                : "Provides maintenance recommendations based on the detected condition and severity."}
            </p>
          </div>

        </div>

      </div>

      {result && (
        <div className="upload-result-card">

          <div className="upload-result-heading">
            <div className="upload-result-success-icon">
              <CheckCircle size={25} />
            </div>

            <div>
              <h2>{t("analysisCompleted")}</h2>
              <p>
                {language === "te"
                  ? "చిత్ర విశ్లేషణ విజయవంతంగా పూర్తయింది"
                  : "Your solar panel image has been analyzed successfully"}
              </p>
            </div>
          </div>

          <div className="upload-disclaimer">
            <AlertCircle size={18} />
            <span>{t("disclaimer")}</span>
          </div>

          <div className="upload-result-grid">

            <div className="upload-result-item">
              <span>{t("predictedCondition")}</span>
              <h3>{getConditionLabel(result.predicted_class)}</h3>
            </div>

            <div className="upload-result-item">
              <span>{t("confidence")}</span>
              <h3>
                {result.confidence_percentage ??
                  (result.confidence * 100).toFixed(2)}
                %
              </h3>
            </div>

            <div className="upload-result-item">
              <span>{t("severity")}</span>
              <h3 style={{ color: severityColor(result.severity) }}>
                {getSeverityLabel(result.severity)}
              </h3>
            </div>

          </div>

          <div className="upload-recommendation">
            <h3>
              <ShieldAlert size={21} />
              {t("maintenance")}
            </h3>

            <p>{result.recommendation}</p>
          </div>

          {result.gradcam_url && (
            <div className="upload-gradcam-section">
              <h3>{t("gradcam")}</h3>

              <p>{t("gradcamDescription")}</p>

              <div className="upload-gradcam-image">
                {gradcamImage ? (
                  <img
                    src={gradcamImage}
                    alt="Grad-CAM explanation"
                  />
                ) : (
                  <p>
                    {language === "te"
                      ? "చిత్రాన్ని లోడ్ చేస్తోంది..."
                      : "Loading Grad-CAM image..."}
                  </p>
                )}
              </div>
            </div>
          )}

          <div className="upload-prediction-id">
            {t("predictionId")}: {result.prediction_id}
          </div>

        </div>
      )}

    </div>
  );
}

export default UploadPage;
