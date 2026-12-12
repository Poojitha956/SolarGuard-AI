
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useLanguage } from "../context/LanguageContext";
import {
  Sun,
  User,
  Mail,
  Phone,
  Lock,
  Eye,
  EyeOff
} from "lucide-react";

const translations = {
  en: {
    title: "Create Account",
    subtitle: "Join SolarGuard AI to monitor your solar panels",
    name: "Full Name",
    email: "Email Address",
    phone: "Phone Number",
    password: "Password",
    confirmPassword: "Confirm Password",
    register: "Create Account",
    registering: "Creating account...",
    haveAccount: "Already have an account?",
    login: "Sign In",
    required: "Please fill in all fields.",
    passwordLength: "Password must contain at least 8 characters.",
    passwordMismatch: "Passwords do not match.",
    invalidPhone: "Enter a valid 10-digit Indian phone number.",
    failed: "Registration failed. Please try again.",
    success: "Registration successful. Please sign in.",
    back: "Back to Home"
  },

  te: {
    title: "ఖాతాను సృష్టించండి",
    subtitle: "మీ సోలార్ ప్యానెల్‌లను పర్యవేక్షించడానికి చేరండి",
    name: "పూర్తి పేరు",
    email: "ఇమెయిల్ చిరునామా",
    phone: "ఫోన్ నంబర్",
    password: "పాస్‌వర్డ్",
    confirmPassword: "పాస్‌వర్డ్ నిర్ధారించండి",
    register: "ఖాతాను సృష్టించండి",
    registering: "ఖాతా సృష్టించబడుతోంది...",
    haveAccount: "ఇప్పటికే ఖాతా ఉందా?",
    login: "సైన్ ఇన్",
    required: "దయచేసి అన్ని వివరాలను నమోదు చేయండి.",
    passwordLength: "పాస్‌వర్డ్ కనీసం 8 అక్షరాలు ఉండాలి.",
    passwordMismatch: "పాస్‌వర్డ్‌లు సరిపోలడం లేదు.",
    invalidPhone: "సరైన 10 అంకెల భారతీయ ఫోన్ నంబర్ నమోదు చేయండి.",
    failed: "నమోదు విఫలమైంది. మళ్లీ ప్రయత్నించండి.",
    success: "నమోదు విజయవంతమైంది. దయచేసి సైన్ ఇన్ చేయండి.",
    back: "హోమ్‌కు తిరిగి వెళ్లండి"
  }
};

export default function Register() {
  const { register } = useAuth();
  const { language } = useLanguage();
  const navigate = useNavigate();

  const t = translations[language] || translations.en;

  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [phone, setPhone] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");

  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError("");

    if (
      !name.trim() ||
      !email.trim() ||
      !phone.trim() ||
      !password ||
      !confirmPassword
    ) {
      setError(t.required);
      return;
    }

    if (!/^[6-9]\d{9}$/.test(phone.trim())) {
      setError(t.invalidPhone);
      return;
    }

    if (password.length < 8) {
      setError(t.passwordLength);
      return;
    }

    if (password !== confirmPassword) {
      setError(t.passwordMismatch);
      return;
    }

    try {
      setSubmitting(true);

      await register(
        name.trim(),
        email.trim(),
        phone.trim(),
        password
      );

      window.alert(t.success);

      navigate("/login", { replace: true });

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

          <label htmlFor="name">{t.name}</label>
          <div className="auth-input-wrapper">
            <User size={18} />
            <input
              id="name"
              type="text"
              placeholder="Enter your name"
              value={name}
              onChange={(e) => setName(e.target.value)}
              autoComplete="name"
              maxLength={120}
              required
            />
          </div>

          <label htmlFor="register-email">{t.email}</label>
          <div className="auth-input-wrapper">
            <Mail size={18} />
            <input
              id="register-email"
              type="email"
              placeholder="example@email.com"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              autoComplete="email"
              maxLength={255}
              required
            />
          </div>

          <label htmlFor="register-phone">{t.phone}</label>
          <div className="auth-input-wrapper">
            <Phone size={18} />
            <input
              id="register-phone"
              type="tel"
              placeholder="10-digit mobile number"
              value={phone}
              onChange={(e) =>
                setPhone(e.target.value.replace(/\D/g, "").slice(0, 10))
              }
              autoComplete="tel-national"
              inputMode="numeric"
              maxLength={10}
              required
            />
          </div>

          <label htmlFor="register-password">{t.password}</label>
          <div className="auth-input-wrapper">
            <Lock size={18} />
            <input
              id="register-password"
              type={showPassword ? "text" : "password"}
              placeholder="At least 8 characters"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              autoComplete="new-password"
              minLength={8}
              required
            />

            <button
              type="button"
              className="auth-password-toggle"
              onClick={() => setShowPassword(!showPassword)}
              aria-label="Toggle password visibility"
            >
              {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
            </button>
          </div>

          <label htmlFor="confirm-password">
            {t.confirmPassword}
          </label>

          <div className="auth-input-wrapper">
            <Lock size={18} />
            <input
              id="confirm-password"
              type={showPassword ? "text" : "password"}
              placeholder="Re-enter your password"
              value={confirmPassword}
              onChange={(e) => setConfirmPassword(e.target.value)}
              autoComplete="new-password"
              required
            />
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
            {submitting ? t.registering : t.register}
          </button>

        </form>

        <p className="auth-switch">
          {t.haveAccount}{" "}
          <Link to="/login">{t.login}</Link>
        </p>

        <Link to="/" className="auth-back-link">
          ← {t.back}
        </Link>

      </div>
    </div>
  );
}
