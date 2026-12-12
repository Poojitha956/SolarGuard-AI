
import {
  Sun,
  Activity,
  Globe,
  Moon,
  LogOut,
  UserCircle
} from "lucide-react";

import { useLanguage } from "../context/LanguageContext";
import { useTheme } from "../context/ThemeContext";
import { useAuth } from "../context/AuthContext";
import { useNavigate } from "react-router-dom";

function Navbar() {
  const { language, setLanguage, t } = useLanguage();
  const { theme, toggleTheme } = useTheme();
  const { user, logout } = useAuth();

  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/login", { replace: true });
  };

  return (
    <header className="navbar">

      <div className="navbar-title-section">
        <div className="navbar-brand-icon">
          <Sun size={23} />
        </div>

        <div>
          <span className="navbar-heading">
            {t("navbarTitle")}
          </span>

          <p>{t("navbarSubtitle")}</p>
        </div>
      </div>

      <div className="navbar-right">

        <div className="system-status">
          <Activity size={15} />
          <span className="status-dot"></span>
          {t("online")}
        </div>

        {/* Theme toggle */}
        <button
          className="theme-toggle"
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

        {/* Language selector */}
        <div className="navbar-language">
          <Globe size={16} />

          <div className="language-switch">
            <button
              className={language === "en" ? "active" : ""}
              onClick={() => setLanguage("en")}
            >
              English
            </button>

            <button
              className={language === "te" ? "active" : ""}
              onClick={() => setLanguage("te")}
            >
              తెలుగు
            </button>
          </div>
        </div>

        {/* Logged-in user */}
        <div className="navbar-profile">
          <UserCircle size={20} />

          <span>
            {user?.name || "User"}
          </span>
        </div>

        {/* Logout */}
        <button
          type="button"
          className="navbar-logout"
          onClick={handleLogout}
          title="Logout"
          aria-label="Logout"
        >
          <LogOut size={18} />
          <span>
            {language === "te" ? "లాగ్అవుట్" : "Logout"}
          </span>
        </button>

      </div>
    </header>
  );
}

export default Navbar;
