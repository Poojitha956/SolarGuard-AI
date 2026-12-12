
import { useEffect, useState } from "react";

import {
  History as HistoryIcon,
  Download,
  RefreshCw,
  AlertCircle,
  FileImage,
  CheckCircle,
  CalendarDays,
  Activity,
  Search,
  Filter,
  X
} from "lucide-react";

import { useLanguage } from "../context/LanguageContext";
import api from "../api";

function History() {
  const { language, t } = useLanguage();

  const [records, setRecords] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [downloadingId, setDownloadingId] = useState(null);
  const [imageUrls, setImageUrls] = useState({});

  const [searchTerm, setSearchTerm] = useState("");
  const [severityFilter, setSeverityFilter] = useState("all");
  const [conditionFilter, setConditionFilter] = useState("all");

  const isTelugu = language === "te";

  const formatDate = (value) => {
    if (!value) return t("dateUnavailable");

    const hasTimezone = /Z$|[+-]\d{2}:\d{2}$/.test(value);

    const date = new Date(
      hasTimezone ? value : `${value}Z`
    );

    if (Number.isNaN(date.getTime())) {
      return t("dateUnavailable");
    }

    return date.toLocaleString(
      isTelugu ? "te-IN" : "en-IN",
      {
        timeZone: "Asia/Kolkata",
        day: "2-digit",
        month: "2-digit",
        year: "numeric",
        hour: "2-digit",
        minute: "2-digit",
        second: "2-digit",
        hour12: true
      }
    );
  };

  const getConditionLabel = (condition) => {
    if (!isTelugu) return condition;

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

  // Fetch the logged-in user's prediction history.
  const fetchHistory = async () => {
    try {
      setLoading(true);
      setError("");

      const response = await api.get("/api/history");

      setRecords(response.data.history || []);
    } catch (err) {
      console.error("History error:", err);
      setError(t("historyError"));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchHistory();
  }, []);

  // Load history thumbnails with JWT authentication.
  useEffect(() => {
    let active = true;
    const createdUrls = [];

    const loadImages = async () => {
      const recordsWithImages = records.filter(
        (record) => record.image_url
      );

      const results = await Promise.all(
        recordsWithImages.map(async (record) => {
          try {
            const response = await api.get(record.image_url, {
              responseType: "blob"
            });

            const objectUrl = URL.createObjectURL(response.data);
            createdUrls.push(objectUrl);

            return [record.id, objectUrl];
          } catch (err) {
            console.error(
              `Unable to load image for prediction ${record.id}:`,
              err
            );

            return [record.id, null];
          }
        })
      );

      if (active) {
        setImageUrls(Object.fromEntries(results));
      }
    };

    setImageUrls({});
    loadImages();

    return () => {
      active = false;

      createdUrls.forEach((url) => {
        URL.revokeObjectURL(url);
      });
    };
  }, [records]);

  // Download PDF report using the authenticated API.
  const downloadReport = async (id) => {
    try {
      setDownloadingId(id);

      const response = await api.get(
        `/api/report/${id}`,
        {
          params: { language },
          responseType: "blob"
        }
      );

      const contentType = response.headers["content-type"] || "";

      if (!contentType.includes("application/pdf")) {
        throw new Error("The server did not return a valid PDF.");
      }

      const blob = new Blob([response.data], {
        type: "application/pdf"
      });

      const url = window.URL.createObjectURL(blob);
      const link = document.createElement("a");

      link.href = url;
      link.download = `SolarGuard_Report_${id}.pdf`;

      document.body.appendChild(link);
      link.click();
      link.remove();

      window.setTimeout(() => {
        window.URL.revokeObjectURL(url);
      }, 1000);

    } catch (err) {
      console.error("Report download error:", err);

      alert(
        err.message === "The server did not return a valid PDF."
          ? t("invalidPDF")
          : t("pdfError")
      );
    } finally {
      setDownloadingId(null);
    }
  };

  const getSeverityClass = (severity) => {
    const value = severity?.toLowerCase();

    if (value === "high") return "severity-high";
    if (value === "medium") return "severity-medium";

    return "severity-low";
  };

  // Search and filter records.
  const filteredRecords = records.filter((record) => {
    const category = record.predicted_class || "";
    const severity = (record.severity || "").toLowerCase();

    const search = searchTerm.trim().toLowerCase();

    const matchesSearch =
      category.toLowerCase().includes(search) ||
      getConditionLabel(category).toLowerCase().includes(search);

    const matchesSeverity =
      severityFilter === "all" || severity === severityFilter;

    const matchesCondition =
      conditionFilter === "all" ||
      (conditionFilter === "clean" && category === "Clean") ||
      (conditionFilter === "faulty" && category !== "Clean");

    return matchesSearch && matchesSeverity && matchesCondition;
  });

  const clearFilters = () => {
    setSearchTerm("");
    setSeverityFilter("all");
    setConditionFilter("all");
  };

  const hasActiveFilters =
    searchTerm !== "" ||
    severityFilter !== "all" ||
    conditionFilter !== "all";

  return (
    <div className="history-page">

      <div className="history-header">
        <div>
          <span className="history-eyebrow">
            <Activity size={15} />
            SolarGuard AI Records
          </span>

          <h1>{t("historyTitle")}</h1>
          <p>{t("historyDescription")}</p>
        </div>

        <button
          className="history-refresh-btn"
          onClick={fetchHistory}
          disabled={loading}
        >
          <RefreshCw
            size={17}
            className={loading ? "history-spinner" : ""}
          />
          {t("refresh")}
        </button>
      </div>

      {loading ? (
        <div className="history-message">
          <RefreshCw
            className="history-spinner"
            size={30}
          />
          <p>{t("loadingHistory")}</p>
        </div>
      ) : error ? (
        <div className="history-message history-error">
          <AlertCircle size={30} />
          <p>{error}</p>

          <button onClick={fetchHistory}>
            {t("tryAgain")}
          </button>
        </div>
      ) : records.length === 0 ? (
        <div className="history-empty">
          <div className="history-empty-icon">
            <HistoryIcon size={42} />
          </div>

          <h2>{t("noPredictions")}</h2>
          <p>{t("noPredictionsDescription")}</p>
        </div>
      ) : (
        <>
          <div className="history-summary">
            <div className="history-summary-icon">
              <FileImage size={25} />
            </div>

            <div>
              <h3>{records.length}</h3>
              <p>{t("recentPredictions")}</p>
            </div>

            <div
              className="history-summary-status"
              style={{
                color: "#a8e5b8",
                fontWeight: 600
              }}
            >
              <CheckCircle size={17} color="#a8e5b8" />

              <span
                style={{
                  color: "#a8e5b8",
                  WebkitTextFillColor: "#a8e5b8"
                }}
              >
                {isTelugu
                  ? "రికార్డులు అందుబాటులో ఉన్నాయి"
                  : "Records available"}
              </span>
            </div>
          </div>

          <div className="history-filter-card">
            <div className="history-filter-heading">
              <Filter size={19} />
              <h3>
                {isTelugu
                  ? "శోధించండి మరియు ఫిల్టర్ చేయండి"
                  : "Search & Filter"}
              </h3>
            </div>

            <div className="history-filter-grid">
              <div className="history-search-box">
                <Search size={18} />

                <input
                  type="text"
                  placeholder={
                    isTelugu
                      ? "ఫాల్ట్ కేటగిరీని శోధించండి..."
                      : "Search fault category..."
                  }
                  value={searchTerm}
                  onChange={(event) => setSearchTerm(event.target.value)}
                />
              </div>

              <select
                value={severityFilter}
                onChange={(event) => setSeverityFilter(event.target.value)}
              >
                <option value="all">
                  {isTelugu ? "అన్ని తీవ్రతలు" : "All Severities"}
                </option>
                <option value="low">
                  {isTelugu ? "తక్కువ" : "Low"}
                </option>
                <option value="medium">
                  {isTelugu ? "మధ్యస్థం" : "Medium"}
                </option>
                <option value="high">
                  {isTelugu ? "అధికం" : "High"}
                </option>
              </select>

              <select
                value={conditionFilter}
                onChange={(event) => setConditionFilter(event.target.value)}
              >
                <option value="all">
                  {isTelugu ? "అన్ని పరిస్థితులు" : "All Conditions"}
                </option>
                <option value="clean">
                  {isTelugu ? "శుభ్రమైన ప్యానెల్స్" : "Clean Panels"}
                </option>
                <option value="faulty">
                  {isTelugu ? "లోపం ఉన్న ప్యానెల్స్" : "Faulty Panels"}
                </option>
              </select>

              <button
                className="history-clear-btn"
                onClick={clearFilters}
                disabled={!hasActiveFilters}
              >
                <X size={16} />
                {isTelugu ? "ఫిల్టర్లను తొలగించండి" : "Clear Filters"}
              </button>
            </div>

            <p className="history-filter-count">
              {isTelugu
                ? `${filteredRecords.length} రికార్డులు చూపబడుతున్నాయి`
                : `Showing ${filteredRecords.length} of ${records.length} records`}
            </p>
          </div>

          {filteredRecords.length === 0 ? (
            <div className="history-empty history-filter-empty">
              <div className="history-empty-icon">
                <Search size={38} />
              </div>

              <h2>
                {isTelugu ? "రికార్డులు కనుగొనబడలేదు" : "No matching records"}
              </h2>

              <p>
                {isTelugu
                  ? "మీ శోధన లేదా ఫిల్టర్లను మార్చండి."
                  : "Try changing your search or filters."}
              </p>

              <button
                className="history-clear-btn"
                onClick={clearFilters}
              >
                {isTelugu ? "ఫిల్టర్లను తొలగించండి" : "Clear Filters"}
              </button>
            </div>
          ) : (
            <div className="history-list">
              {filteredRecords.map((record) => (
                <div
                  className="history-card"
                  key={record.id}
                >
                  <div className="history-image">
                    {imageUrls[record.id] ? (
                      <img
                        src={imageUrls[record.id]}
                        alt="Analyzed solar panel"
                      />
                    ) : (
                      <div className="history-image-fallback">
                        <FileImage size={38} />
                      </div>
                    )}
                  </div>

                  <div className="history-details">
                    <h3>
                      {getConditionLabel(
                        record.predicted_class || "Unknown Condition"
                      )}
                    </h3>

                    <p className="history-confidence">
                      {t("confidence")}:{" "}
                      {Number(
                        record.confidence_percentage ??
                        Number(record.confidence) * 100
                      ).toFixed(2)}
                      %
                    </p>

                    <span
                      className={`severity-badge ${getSeverityClass(
                        record.severity
                      )}`}
                    >
                      {getSeverityLabel(record.severity)}{" "}
                      {t("severity")}
                    </span>

                    <p className="history-date">
                      <CalendarDays size={14} />
                      {formatDate(record.created_at)}
                    </p>
                  </div>

                  <button
                    className="history-download-btn"
                    onClick={() => downloadReport(record.id)}
                    disabled={downloadingId === record.id}
                  >
                    {downloadingId === record.id ? (
                      <RefreshCw
                        size={17}
                        className="history-spinner"
                      />
                    ) : (
                      <Download size={17} />
                    )}

                    {downloadingId === record.id
                      ? t("downloading")
                      : t("downloadPDF")}
                  </button>
                </div>
              ))}
            </div>
          )}
        </>
      )}
    </div>
  );
}

export default History;
