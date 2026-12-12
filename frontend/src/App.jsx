
import { useEffect, useState } from "react";
import {
  BrowserRouter,
  Routes,
  Route,
  Outlet,
  Link,
  Navigate
} from "react-router-dom";

import { Sun, Moon } from "lucide-react";

import Sidebar from "./components/Sidebar";
import Navbar from "./components/Navbar";

import Dashboard from "./pages/Dashboard";
import UploadPage from "./pages/Upload";
import History from "./pages/History";
import Login from "./pages/Login";
import Register from "./pages/Register";

import {
  LanguageProvider,
  useLanguage
} from "./context/LanguageContext";

import {
  ThemeProvider,
  useTheme
} from "./context/ThemeContext";

import {
  AuthProvider,
  useAuth
} from "./context/AuthContext";

import "./App.css";

const animatedWords = {
  en: ["Detect", "Analyze", "Protect", "Monitor", "Improve"],
  te: ["గుర్తించండి", "విశ్లేషించండి", "రక్షించండి", "పర్యవేక్షించండి", "మెరుగుపరచండి"]
};

function LandingPage() {
  const { language } = useLanguage();
  const { theme, toggleTheme } = useTheme();
  const { isAuthenticated } = useAuth();

  const [wordIndex, setWordIndex] = useState(0);
  const [displayText, setDisplayText] = useState("");
  const [deleting, setDeleting] = useState(false);

  const words = animatedWords[language] || animatedWords.en;

  useEffect(() => {
    setWordIndex(0);
    setDisplayText("");
    setDeleting(false);
  }, [language]);

  useEffect(() => {
    const currentWord = words[wordIndex];

    const delay = deleting
      ? 65
      : displayText.length === currentWord.length
        ? 1100
        : 130;

    const timer = setTimeout(() => {
      if (!deleting) {
        if (displayText.length < currentWord.length) {
          setDisplayText(
            currentWord.substring(0, displayText.length + 1)
          );
        } else {
          setDeleting(true);
        }
      } else {
        if (displayText.length > 0) {
          setDisplayText(
            currentWord.substring(0, displayText.length - 1)
          );
        } else {
          setDeleting(false);
          setWordIndex(
            (previous) => (previous + 1) % words.length
          );
        }
      }
    }, delay);

    return () => clearTimeout(timer);
  }, [displayText, deleting, wordIndex, words]);

  const content = {
    en: {
      home: "Home",
      aboutNav: "About",
      featuresNav: "Features",
      howNav: "How It Works",
      getStarted: "Get Started",
      heroTag: "SMART SOLAR MONITORING",
      heroTitle: "Protect Your Solar Investment with AI",
      heroDescription:
        "Detect solar panel faults intelligently. Upload an image, discover potential issues, and receive useful maintenance recommendations.",
      explore: "Explore Features",
      aboutLabel: "ABOUT US",
      aboutTitle: "About SolarGuard AI",
      aboutDescription:
        "SolarGuard AI is an intelligent solar panel fault detection system designed to help identify panel issues through image analysis and artificial intelligence.",
      howLabel: "SIMPLE AND INTELLIGENT",
      howTitle: "How It Works",
      howDescription:
        "Inspect your solar panels in three simple steps using AI-powered image analysis.",
      steps: [
        {
          number: "01",
          icon: "📤",
          title: "Upload Solar Image",
          description:
            "Upload a clear image of your solar panel in JPG or PNG format."
        },
        {
          number: "02",
          icon: "🧠",
          title: "AI Analyzes the Image",
          description:
            "Our MobileNetV2 model analyzes the image and identifies the possible panel condition."
        },
        {
          number: "03",
          icon: "📊",
          title: "Get Inspection Results",
          description:
            "View the detected condition, confidence, severity, Grad-CAM visualization and maintenance recommendations."
        }
      ],
      featureLabel: "WHAT WE OFFER",
      featureTitle: "Powerful Features",
      featureDescription:
        "Everything you need to analyze solar panel conditions in one place.",
      features: [
        {
          title: "AI Fault Detection",
          description:
            "Analyze solar panel images and identify different types of faults using deep learning."
        },
        {
          title: "Grad-CAM Visualization",
          description:
            "Understand which image regions influenced the AI model's prediction."
        },
        {
          title: "Severity Assessment",
          description:
            "View fault severity levels and receive useful maintenance recommendations."
        },
        {
          title: "PDF Inspection Reports",
          description:
            "Generate and download detailed reports of your solar panel inspections."
        }
      ],
      footer: "Intelligent Solar Panel Fault Detection",
      rights: "All rights reserved."
    },

    te: {
      home: "హోమ్",
      aboutNav: "గురించి",
      featuresNav: "ఫీచర్లు",
      howNav: "పని చేసే విధానం",
      getStarted: "ప్రారంభించండి",
      heroTag: "స్మార్ట్ సోలార్ పర్యవేక్షణ",
      heroTitle: "AIతో మీ సోలార్ పెట్టుబడిని రక్షించండి",
      heroDescription:
        "సోలార్ ప్యానెల్ లోపాలను గుర్తించండి. చిత్రాన్ని అప్‌లోడ్ చేసి, సమస్యలను తెలుసుకొని, నిర్వహణ సూచనలను పొందండి.",
      explore: "ఫీచర్లను చూడండి",
      aboutLabel: "మా గురించి",
      aboutTitle: "SolarGuard AI గురించి",
      aboutDescription:
        "SolarGuard AI అనేది చిత్ర విశ్లేషణ మరియు కృత్రిమ మేధస్సు ద్వారా సోలార్ ప్యానెల్ సమస్యలను గుర్తించే తెలివైన వ్యవస్థ.",
      howLabel: "సులభమైన మరియు తెలివైన విధానం",
      howTitle: "ఇది ఎలా పనిచేస్తుంది?",
      howDescription:
        "AI ఆధారిత చిత్ర విశ్లేషణతో మూడు సులభమైన దశల్లో సోలార్ ప్యానెల్‌లను తనిఖీ చేయండి.",
      steps: [
        {
          number: "01",
          icon: "📤",
          title: "సోలార్ చిత్రాన్ని అప్‌లోడ్ చేయండి",
          description:
            "మీ సోలార్ ప్యానెల్ యొక్క స్పష్టమైన JPG లేదా PNG చిత్రాన్ని అప్‌లోడ్ చేయండి."
        },
        {
          number: "02",
          icon: "🧠",
          title: "AI చిత్రాన్ని విశ్లేషిస్తుంది",
          description:
            "మా MobileNetV2 మోడల్ చిత్రాన్ని విశ్లేషించి ప్యానెల్ పరిస్థితిని గుర్తిస్తుంది."
        },
        {
          number: "03",
          icon: "📊",
          title: "తనిఖీ ఫలితాలను పొందండి",
          description:
            "గుర్తించిన పరిస్థితి, విశ్వసనీయత, తీవ్రత, Grad-CAM విజువలైజేషన్ మరియు నిర్వహణ సూచనలను చూడండి."
        }
      ],
      featureLabel: "మా ప్రత్యేకతలు",
      featureTitle: "ముఖ్యమైన ఫీచర్లు",
      featureDescription:
        "సోలార్ ప్యానెల్ పరిస్థితులను విశ్లేషించడానికి అవసరమైన ఫీచర్లు.",
      features: [
        {
          title: "AI లోపాల గుర్తింపు",
          description:
            "డీప్ లెర్నింగ్ ఉపయోగించి సోలార్ ప్యానెల్ చిత్రాలను విశ్లేషించి లోపాలను గుర్తిస్తుంది."
        },
        {
          title: "Grad-CAM విజువలైజేషన్",
          description:
            "AI అంచనాపై ప్రభావం చూపిన చిత్ర ప్రాంతాలను చూపిస్తుంది."
        },
        {
          title: "లోప తీవ్రత అంచనా",
          description:
            "లోప తీవ్రతను చూపించి నిర్వహణ సూచనలను అందిస్తుంది."
        },
        {
          title: "PDF తనిఖీ నివేదికలు",
          description:
            "సోలార్ ప్యానెల్ తనిఖీ వివరాలతో PDF నివేదికలను రూపొందించి డౌన్‌లోడ్ చేసుకోవచ్చు."
        }
      ],
      footer: "తెలివైన సోలార్ ప్యానెల్ లోపాల గుర్తింపు",
      rights: "అన్ని హక్కులు ప్రత్యేకించబడ్డాయి."
    }
  };

  const t = content[language] || content.en;
  const featureIcons = ["🔍", "🧠", "🛡️", "📄"];

  const startedPath = isAuthenticated
    ? "/dashboard"
    : "/login";

  return (
    <div className="landing-page">

      <header className="landing-navbar">

        <Link to="/" className="landing-brand">
          <span className="landing-brand-icon">☀</span>
          <span>SolarGuard <strong>AI</strong></span>
        </Link>

        <nav className="landing-nav-links">
          <a href="#home">{t.home}</a>
          <a href="#about">{t.aboutNav}</a>
          <a href="#how-it-works">{t.howNav}</a>
          <a href="#features">{t.featuresNav}</a>
        </nav>

        <button
          type="button"
          className="landing-theme-toggle"
          onClick={toggleTheme}
          title={
            theme === "light"
              ? "Switch to Dark Mode"
              : "Switch to Light Mode"
          }
          aria-label={
            theme === "light"
              ? "Switch to Dark Mode"
              : "Switch to Light Mode"
          }
        >
          {theme === "light" ? (
            <>
              <Moon size={18} />
              <span>Dark</span>
            </>
          ) : (
            <>
              <Sun size={18} />
              <span>Light</span>
            </>
          )}
        </button>

        <Link to={startedPath} className="landing-nav-button">
          {isAuthenticated ? "Dashboard" : t.getStarted}
        </Link>

      </header>

      <section className="landing-hero" id="home">
        <div className="landing-hero-content">

          <span className="landing-hero-tag">
            {t.heroTag}
          </span>

          <h1>{t.heroTitle}</h1>

          <div className="landing-animated-line">
            <span className="landing-animated-label">
              {language === "te" ? "మా లక్ష్యం:" : "We"}
            </span>

            <span className="landing-animated-word">
              {displayText}
              <span className="typing-cursor">|</span>
            </span>
          </div>

          <p>{t.heroDescription}</p>

          <div className="landing-hero-actions">
            <Link to={startedPath} className="landing-get-started">
              {t.getStarted} <span>→</span>
            </Link>

            <a href="#features" className="landing-explore-button">
              {t.explore}
            </a>
          </div>

        </div>
      </section>

      <section className="landing-about" id="about">
        <div className="landing-section-heading">
          <span>{t.aboutLabel}</span>
          <h2>{t.aboutTitle}</h2>
          <p>{t.aboutDescription}</p>
        </div>
      </section>

      <section className="landing-how" id="how-it-works">
        <div className="landing-section-heading">
          <span>{t.howLabel}</span>
          <h2>{t.howTitle}</h2>
          <p>{t.howDescription}</p>
        </div>

        <div className="landing-how-grid">
          {t.steps.map((step, index) => (
            <article className="landing-how-card" key={step.number}>

              <div className="landing-how-top">
                <span className="landing-how-number">
                  {step.number}
                </span>

                <span className="landing-how-icon">
                  {step.icon}
                </span>
              </div>

              <h3>{step.title}</h3>
              <p>{step.description}</p>

              {index !== 2 && (
                <span className="landing-how-arrow">→</span>
              )}

            </article>
          ))}
        </div>

        <div className="landing-how-action">
          <Link to={startedPath} className="landing-get-started">
            {t.getStarted} <span>→</span>
          </Link>
        </div>
      </section>

      <section className="landing-features" id="features">
        <div className="landing-section-heading">
          <span>{t.featureLabel}</span>
          <h2>{t.featureTitle}</h2>
          <p>{t.featureDescription}</p>
        </div>

        <div className="landing-feature-grid">
          {t.features.map((feature, index) => (
            <article className="landing-feature-card" key={feature.title}>

              <div className="landing-feature-icon">
                {featureIcons[index]}
              </div>

              <h3>{feature.title}</h3>
              <p>{feature.description}</p>

            </article>
          ))}
        </div>
      </section>

      <footer className="landing-footer">

        <Link to="/" className="landing-footer-brand">
          ☀ SolarGuard AI
        </Link>

        <p>{t.footer}</p>

        <span>
          © {new Date().getFullYear()} SolarGuard AI. {t.rights}
        </span>

      </footer>

    </div>
  );
}

function AppLayout() {
  return (
    <div className="app-layout">
      <Sidebar />

      <div className="main-area">
        <Navbar />

        <main className="main-content">
          <Outlet />
        </main>
      </div>
    </div>
  );
}

// Protect dashboard, upload and history pages.
function ProtectedRoute() {
  const { isAuthenticated, loading } = useAuth();

  if (loading) {
    return (
      <div className="auth-loading">
        <h2>SolarGuard AI</h2>
        <p>Verifying your session...</p>
      </div>
    );
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  return <Outlet />;
}

function App() {
  return (
    <ThemeProvider>
      <LanguageProvider>
        <AuthProvider>
          <BrowserRouter>
            <Routes>

              {/* Public pages */}
              <Route path="/" element={<LandingPage />} />
              <Route path="/login" element={<Login />} />
              <Route path="/register" element={<Register />} />

              {/* Protected application pages */}
              <Route element={<ProtectedRoute />}>
                <Route element={<AppLayout />}>
                  <Route
                    path="/dashboard"
                    element={<Dashboard />}
                  />

                  <Route
                    path="/upload"
                    element={<UploadPage />}
                  />

                  <Route
                    path="/history"
                    element={<History />}
                  />
                </Route>
              </Route>

              {/* Unknown URLs */}
              <Route
                path="*"
                element={<Navigate to="/" replace />}
              />

            </Routes>
          </BrowserRouter>
        </AuthProvider>
      </LanguageProvider>
    </ThemeProvider>
  );
}

export default App;
