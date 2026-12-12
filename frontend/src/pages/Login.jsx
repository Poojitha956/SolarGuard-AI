
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useLanguage } from "../context/LanguageContext";
import { Sun, Mail, Lock, Eye, EyeOff } from "lucide-react";

const API_MESSAGES = {
  en: {
    title: "Welcome Back",
    subtitle: "Sign in to continue to SolarGuard AI",
    identifier: "Email or Phone Number",
    identifierPlaceholder: "Enter your email or phone number",
    password: "Password",
    passwordPlaceholder: "Enter your password",
    login: "Sign In",
    loggingIn: "Signing in...",
    noAccount: "Don't have an account?",
    register: "Create Account",
    required: "Please enter your email or phone number and password.",
    failed: "Login failed. Please try again.",
    back: "Back to Home",
    togglePassword: "Toggle password visibility"
  },

  te: {
    title: "తిరిగి స్వాగతం",
    subtitle: "SolarGuard AI కొనసాగించడానికి సైన్ ఇన్ చేయండి",
    identifier: "ఇమెయిల్ లేదా ఫోన్ నంబర్",
    identifierPlaceholder: "ఇమెయిల్ లేదా ఫోన్ నంబర్ నమోదు చేయండి",
    password: "పాస్‌వర్డ్",
    passwordPlaceholder: "మీ పాస్‌వర్డ్ నమోదు చేయండి",
    login: "సైన్ ఇన్",
    loggingIn: "సైన్ ఇన్ అవుతోంది...",
    noAccount: "ఖాతా లేదా?",
    register: "ఖాతా సృష్టించండి",
    required: "దయచేసి ఇమెయిల్ లేదా ఫోన్ నంబర్ మరియు పాస్‌వర్డ్ నమోదు చేయండి.",
    failed: "లాగిన్ విఫలమైంది. మళ్లీ ప్రయత్నించండి.",
    back: "హోమ్‌కు తిరిగి వెళ్లండి",
    togglePassword: "పాస్‌వర్డ్ చూపించు లేదా దాచు"
  }
};

export default function Login() {
  const { login } = useAuth();
  const { language } = useLanguage();
  const navigate = useNavigate();

  const t = API_MESSAGES[language] || API_MESSAGES.en;

  const [identifier, setIdentifier] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError("");

    if (!identifier.trim() || !password) {
      setError(t.required);
      return;
    }

    try {
      setSubmitting(true);

      await login(identifier.trim(), password);

      navigate("/dashboard", { replace: true });

    } catch (err) {
      setError(
        err.response?.data?.message || t.failed
      );
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="auth-page">
      <div className="auth-card">

        <Link to="/" className="auth-brand">
          <span className="auth-brand-icon">
            <Sun size={25} />
          </span>
          <span>SolarGuard <strong>AI</strong></span>
        </Link>

        <h1>{t.title}</h1>
        <p className="auth-subtitle">{t.subtitle}</p>

        <form onSubmit={handleSubmit}>

          <label htmlFor="identifier">
            {t.identifier}
          </label>

          <div className="auth-input-wrapper">
            <Mail size={18} />

            <input
              id="identifier"
              type="text"
              placeholder={t.identifierPlaceholder}
              value={identifier}
              onChange={(e) => setIdentifier(e.target.value)}
              autoComplete="username"
              required
            />
          </div>

          <label htmlFor="password">
            {t.password}
          </label>

          <div className="auth-input-wrapper">
            <Lock size={18} />

            <input
              id="password"
              type={showPassword ? "text" : "password"}
              placeholder={t.passwordPlaceholder}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              autoComplete="current-password"
              required
            />

            <button
              type="button"
              className="auth-password-toggle"
              onClick={() => setShowPassword(!showPassword)}
              aria-label={t.togglePassword}
            >
              {showPassword
                ? <EyeOff size={18} />
                : <Eye size={18} />
              }
            </button>
          </div>

          {error && (
            <div className="auth-error" role="alert">
              {error}
            </div>
          )}

          <button
            type="submit"
            className="auth-submit-button"
            disabled={submitting}
          >
            {submitting ? t.loggingIn : t.login}
          </button>

        </form>

        <p className="auth-switch">
          {t.noAccount}{" "}
          <Link to="/register">{t.register}</Link>
        </p>

        <Link to="/" className="auth-back-link">
          ← {t.back}
        </Link>

      </div>
    </div>
  );
}
