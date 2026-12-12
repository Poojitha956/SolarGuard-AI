
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  Activity,
  ArrowRight,
  BarChart3,
  CheckCircle,
  ClipboardList,
  FileImage,
  ShieldCheck,
  Sun,
  Upload,
  Zap,
  Clock,
  Image as ImageIcon
} from "lucide-react";
import {
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  Tooltip,
  Legend,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid
} from "recharts";

import { useLanguage } from "../context/LanguageContext";
import api from "../api";

const CHART_COLORS = {
  clean: "#278653",
  faulty: "#e58a35",
  low: "#278653",
  medium: "#e5ad36",
  high: "#d9534f",
  categories: [
    "#278653",
    "#4f83cc",
    "#e5ad36",
    "#d9534f",
    "#8b6bc1",
    "#42a5a0"
  ]
};

function Dashboard() {
  const { t, language } = useLanguage();

  const [statistics, setStatistics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [recentHistory, setRecentHistory] = useState([]);
  const [historyLoading, setHistoryLoading] = useState(true);
  const [historyError, setHistoryError] = useState("");

  const [imageUrls, setImageUrls] = useState({});

  // Fetch recent history using the authenticated API.
  useEffect(() => {
    let active = true;

    const fetchRecentHistory = async () => {
      try {
        const response = await api.get("/api/history");

        if (active) {
          setRecentHistory((response.data.history || []).slice(0, 5));
          setHistoryError("");
        }
      } catch (err) {
        if (active) {
          setHistoryError("historyError");
        }
      } finally {
        if (active) {
          setHistoryLoading(false);
        }
      }
    };

    fetchRecentHistory();

    const interval = setInterval(fetchRecentHistory, 30000);

    return () => {
      active = false;
      clearInterval(interval);
    };
  }, []);

  // Fetch statistics using the authenticated API.
  useEffect(() => {
    let active = true;

    const fetchStatistics = async () => {
      try {
        const response = await api.get("/api/statistics");
        const data = response.data;

        if (!data.success) {
          throw new Error("statisticsFailed");
        }

        if (active) {
          setStatistics(data);
          setError("");
        }
      } catch (err) {
        if (active) {
          setError(
            err.message === "statisticsFailed"
              ? "statisticsFailed"
              : "statisticsError"
          );
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    };

    fetchStatistics();

    const interval = setInterval(fetchStatistics, 30000);

    return () => {
      active = false;
      clearInterval(interval);
    };
  }, []);

  // Load recent images with JWT authentication.
  useEffect(() => {
    let active = true;
    const objectUrls = [];

    const loadImages = async () => {
      const imageEntries = await Promise.all(
        recentHistory.map(async (record) => {
          if (!record.image_url) {
            return [record.id, ""];
          }

          try {
            const response = await api.get(record.image_url, {
              responseType: "blob"
            });

            const objectUrl = URL.createObjectURL(response.data);
            objectUrls.push(objectUrl);

            return [record.id, objectUrl];
          } catch (err) {
            return [record.id, ""];
          }
        })
      );

      if (active) {
        setImageUrls(Object.fromEntries(imageEntries));
      }
    };

    if (recentHistory.length > 0) {
      loadImages();
    } else {
      setImageUrls({});
    }

    return () => {
      active = false;
      objectUrls.forEach((url) => URL.revokeObjectURL(url));
    };
  }, [recentHistory]);

  const formatDate = (dateValue) => {
    if (!dateValue) return "—";

    const date = new Date(dateValue);

    if (Number.isNaN(date.getTime())) return "—";

    return date.toLocaleString(
      language === "te" ? "te-IN" : "en-IN",
      {
        day: "numeric",
        month: "short",
        year: "numeric",
        hour: "2-digit",
        minute: "2-digit",
        timeZone: "Asia/Kolkata"
      }
    );
  };

  const getConfidence = (record) => {
    const value = Number(
      record.confidence_percentage ?? record.confidence ?? 0
    );

    if (Number.isNaN(value)) return 0;

    return value <= 1 ? value * 100 : value;
  };

  const getCategoryLabel = (category) => {
    const categoryTranslations = {
      "Bird-drop": "birdDrop",
      Clean: "cleanCategory",
      Dusty: "dusty",
      "Electrical-damage": "electricalDamage",
      "Physical-Damage": "physicalDamage",
      "Snow-Covered": "snowCovered"
    };

    return t(categoryTranslations[category]) || category;
  };

  const getSeverityLabel = (severity) => {
    if (!severity) return "—";

    const key = severity.toLowerCase();
    return t(key) || severity;
  };

  const systemCards = [
    {
      icon: Activity,
      label: t("aiModel"),
      value: t("ready"),
      description: "MobileNetV2",
      color: "green"
    },
    {
      icon: ShieldCheck,
      label: t("faultCategories"),
      value: "06",
      description: t("detectionClasses"),
      color: "blue"
    },
    {
      icon: ClipboardList,
      label: t("inspectionReports"),
      value: "PDF",
      description: t("downloadableReports"),
      color: "orange"
    }
  ];

  const predictionCards = statistics
    ? [
        {
          icon: BarChart3,
          label: t("totalPredictions"),
          value: statistics.total_predictions,
          description: t("recordedInspections"),
          color: "blue"
        },
        {
          icon: CheckCircle,
          label: t("cleanPanels"),
          value: statistics.clean_panels,
          description: t("predictedClean"),
          color: "green"
        },
        {
          icon: Activity,
          label: t("faultyPanels"),
          value: statistics.faulty_panels,
          description: t("otherConditions"),
          color: "orange"
        },
        {
          icon: ShieldCheck,
          label: t("highSeverity"),
          value: statistics.high_severity,
          description: t("qualifiedInspection"),
          color: "orange"
        },
        {
          icon: Activity,
          label: t("mediumSeverity"),
          value: statistics.medium_severity,
          description: t("requireAttention"),
          color: "blue"
        },
        {
          icon: CheckCircle,
          label: t("lowSeverity"),
          value: statistics.low_severity,
          description: t("routineMonitoring"),
          color: "green"
        }
      ]
    : [];

  const conditionData = statistics
    ? [
        {
          name: t("cleanPanelLabel"),
          value: statistics.clean_panels
        },
        {
          name: t("faultyPanelLabel"),
          value: statistics.faulty_panels
        }
      ]
    : [];

  const severityData = statistics
    ? [
        { name: t("low"), value: statistics.low_severity },
        { name: t("medium"), value: statistics.medium_severity },
        { name: t("high"), value: statistics.high_severity }
      ]
    : [];

  const categoryKeys = [
    ["Bird-drop", "birdDrop"],
    ["Clean", "cleanCategory"],
    ["Dusty", "dusty"],
    ["Electrical-damage", "electricalDamage"],
    ["Physical-Damage", "physicalDamage"],
    ["Snow-Covered", "snowCovered"]
  ];

  const categoryData = statistics
    ? categoryKeys.map(([category, labelKey]) => ({
        name: t(labelKey),
        count: statistics.fault_distribution?.[category] || 0
      }))
    : [];

  const actions = [
    {
      icon: Upload,
      title: t("uploadPanel"),
      description: t("uploadDescription"),
      link: "/upload",
      action: t("startInspection"),
      color: "green"
    },
    {
      icon: BarChart3,
      title: t("history"),
      description: t("viewHistory"),
      link: "/history",
      action: t("viewHistory"),
      color: "purple"
    },
    {
      icon: FileImage,
      title: t("aiImageAnalysis"),
      description: t("analysisDescription"),
      link: "/upload",
      action: t("startAnalysis"),
      color: "orange"
    }
  ];

  return (
    <div className="dashboard-page">
      <section className="dashboard-welcome">
        <div className="dashboard-welcome-content">
          <span className="dashboard-eyebrow">SOLARGUARD AI</span>
          <h1>{t("welcomeTitle")}</h1>
          <p>{t("welcomeDescription")}</p>

          <Link to="/upload" className="dashboard-primary-button">
            <Upload size={17} />
            {t("uploadPanel")}
            <ArrowRight size={17} />
          </Link>
        </div>

        <div className="dashboard-welcome-icon">
          <Sun size={100} strokeWidth={1.2} />
        </div>
      </section>

      <section className="dashboard-section">
        <div className="dashboard-section-heading">
          <div>
            <span>AI SYSTEM</span>
            <h2>{t("welcomeLabel")}</h2>
          </div>

          <div className="dashboard-status">
            <span></span>
            {t("ready")}
          </div>
        </div>

        <div className="dashboard-card-grid system-card-grid">
          {systemCards.map((card) => {
            const Icon = card.icon;

            return (
              <article className="dashboard-stat-card" key={card.label}>
                <div className={`dashboard-stat-icon ${card.color}`}>
                  <Icon size={23} />
                </div>

                <div className="dashboard-stat-details">
                  <p>{card.label}</p>
                  <h3>{card.value}</h3>
                  <span>{card.description}</span>
                </div>
              </article>
            );
          })}
        </div>
      </section>

      <section className="dashboard-section">
        <div className="dashboard-section-heading">
          <div>
            <span>INSPECTION ANALYTICS</span>
            <h2>{t("predictionOverview")}</h2>
            <p>{t("overallStatistics")}</p>
          </div>
        </div>

        {loading && (
          <div className="dashboard-message">
            {t("loadingStatistics")}
          </div>
        )}

        {error && (
          <div className="dashboard-message dashboard-error">
            {t(error) || t("statisticsError")}
          </div>
        )}

        {statistics && !loading && (
          <>
            <div className="dashboard-card-grid prediction-card-grid">
              {predictionCards.map((card) => {
                const Icon = card.icon;

                return (
                  <article className="dashboard-stat-card" key={card.label}>
                    <div className={`dashboard-stat-icon ${card.color}`}>
                      <Icon size={23} />
                    </div>

                    <div className="dashboard-stat-details">
                      <p>{card.label}</p>
                      <h3>{card.value}</h3>
                      <span>{card.description}</span>
                    </div>
                  </article>
                );
              })}
            </div>

            <div className="dashboard-charts-grid">
              <article className="dashboard-chart-card">
                <div className="dashboard-chart-heading">
                  <h3>{t("chartPanelCondition")}</h3>
                  <p>{t("chartPanelConditionDescription")}</p>
                </div>

                <div className="dashboard-chart-container">
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie
                        data={conditionData}
                        dataKey="value"
                        nameKey="name"
                        cx="50%"
                        cy="50%"
                        innerRadius={65}
                        outerRadius={100}
                        paddingAngle={4}
                        label={({ value }) => value}
                      >
                        <Cell fill={CHART_COLORS.clean} />
                        <Cell fill={CHART_COLORS.faulty} />
                      </Pie>
                      <Tooltip />
                      <Legend verticalAlign="bottom" />
                    </PieChart>
                  </ResponsiveContainer>
                </div>
              </article>

              <article className="dashboard-chart-card">
                <div className="dashboard-chart-heading">
                  <h3>{t("chartSeverityDistribution")}</h3>
                  <p>{t("chartSeverityDescription")}</p>
                </div>

                <div className="dashboard-chart-container">
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie
                        data={severityData}
                        dataKey="value"
                        nameKey="name"
                        cx="50%"
                        cy="50%"
                        innerRadius={65}
                        outerRadius={100}
                        paddingAngle={4}
                        label={({ value }) => value}
                      >
                        <Cell fill={CHART_COLORS.low} />
                        <Cell fill={CHART_COLORS.medium} />
                        <Cell fill={CHART_COLORS.high} />
                      </Pie>
                      <Tooltip />
                      <Legend verticalAlign="bottom" />
                    </PieChart>
                  </ResponsiveContainer>
                </div>
              </article>

              <article className="dashboard-chart-card dashboard-category-chart">
                <div className="dashboard-chart-heading">
                  <h3>{t("chartFaultDistribution")}</h3>
                  <p>{t("chartFaultDescription")}</p>
                </div>

                <div className="dashboard-category-chart-container">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart
                      data={categoryData}
                      margin={{ top: 15, right: 15, left: 0, bottom: 45 }}
                    >
                      <CartesianGrid
                        strokeDasharray="3 3"
                        vertical={false}
                      />

                      <XAxis
                        dataKey="name"
                        angle={-25}
                        textAnchor="end"
                        interval={0}
                        tick={{ fontSize: 11 }}
                      />

                      <YAxis allowDecimals={false} />
                      <Tooltip />

                      <Bar
                        dataKey="count"
                        name={t("predictionsLabel")}
                        radius={[6, 6, 0, 0]}
                      >
                        {categoryData.map((entry, index) => (
                          <Cell
                            key={entry.name}
                            fill={
                              CHART_COLORS.categories[
                                index % CHART_COLORS.categories.length
                              ]
                            }
                          />
                        ))}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </article>
            </div>
          </>
        )}
      </section>

      <section className="dashboard-section">
        <div className="dashboard-section-heading">
          <div>
            <span>RECENT INSPECTIONS</span>
            <h2>{t("recentActivity")}</h2>
            <p>{t("recentActivityDescription")}</p>
          </div>

          <Link to="/history" className="dashboard-view-all">
            {t("viewAllHistory")}
            <ArrowRight size={16} />
          </Link>
        </div>

        {historyLoading && (
          <div className="dashboard-message">
            {t("loadingRecentActivity")}
          </div>
        )}

        {historyError && (
          <div className="dashboard-message dashboard-error">
            {t("historyError")}
          </div>
        )}

        {!historyLoading && !historyError && recentHistory.length === 0 && (
          <div className="dashboard-message">
            {t("noRecentActivity")}
          </div>
        )}

        {!historyLoading && recentHistory.length > 0 && (
          <div className="dashboard-recent-list">
            {recentHistory.map((record) => {
              const confidence = getConfidence(record);
              const severityClass = (record.severity || "low").toLowerCase();

              return (
                <article className="dashboard-recent-card" key={record.id}>
                  <div className="dashboard-recent-image">
                    {imageUrls[record.id] ? (
                      <img
                        src={imageUrls[record.id]}
                        alt={record.predicted_class || "Solar panel"}
                      />
                    ) : (
                      <ImageIcon size={25} />
                    )}
                  </div>

                  <div className="dashboard-recent-details">
                    <h3>{getCategoryLabel(record.predicted_class)}</h3>

                    <div className="dashboard-recent-meta">
                      <span>
                        {t("confidenceLabel")}: {confidence.toFixed(2)}%
                      </span>

                      <span>
                        <Clock size={13} />
                        {formatDate(record.created_at)}
                      </span>
                    </div>
                  </div>

                  <span
                    className={`dashboard-severity-badge ${severityClass}`}
                  >
                    {getSeverityLabel(record.severity)}
                  </span>
                </article>
              );
            })}
          </div>
        )}
      </section>

      <section className="dashboard-section">
        <div className="dashboard-section-heading">
          <div>
            <span>GET STARTED</span>
            <h2>{t("quickActions")}</h2>
            <p>{t("chooseAction")}</p>
          </div>
        </div>

        <div className="dashboard-action-grid">
          {actions.map((item) => {
            const Icon = item.icon;

            return (
              <Link
                to={item.link}
                className="dashboard-action-card"
                key={item.title}
              >
                <div className={`dashboard-action-icon ${item.color}`}>
                  <Icon size={25} />
                </div>

                <h3>{item.title}</h3>
                <p>{item.description}</p>

                <span className="dashboard-action-link">
                  {item.action}
                  <ArrowRight size={16} />
                </span>
              </Link>
            );
          })}
        </div>
      </section>

      <section className="dashboard-tip">
        <div className="dashboard-tip-icon">
          <Zap size={25} />
        </div>

        <div>
          <h3>{t("smartInspection")}</h3>
          <p>{t("smartDescription")}</p>
        </div>
      </section>
    </div>
  );
}

export default Dashboard;
