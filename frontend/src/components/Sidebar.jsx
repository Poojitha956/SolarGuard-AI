
import { NavLink } from "react-router-dom";
import {
  Sun,
  LayoutDashboard,
  Upload,
  History,
  Activity,
  Sparkles
} from "lucide-react";

import { useLanguage } from "../context/LanguageContext";

function Sidebar() {
  const { t } = useLanguage();

  return (
    <aside className="sidebar">
      <div className="brand">
        <div className="brand-icon">
          <Sun size={28} />
        </div>

        <div className="brand-details">
          <h2>{t("brand")}</h2>
          <span>{t("inspection")}</span>
        </div>
      </div>

      <div className="sidebar-divider"></div>

      <p className="menu-label">{t("mainMenu")}</p>

      <nav className="sidebar-nav">
        <NavLink
          to="/dashboard"
          className={({ isActive }) =>
            isActive ? "sidebar-link active" : "sidebar-link"
          }
        >
          <LayoutDashboard size={19} />
          <span>{t("dashboard")}</span>
        </NavLink>

        <NavLink
          to="/upload"
          className={({ isActive }) =>
            isActive ? "sidebar-link active" : "sidebar-link"
          }
        >
          <Upload size={19} />
          <span>{t("uploadImage")}</span>
        </NavLink>

        <NavLink
          to="/history"
          className={({ isActive }) =>
            isActive ? "sidebar-link active" : "sidebar-link"
          }
        >
          <History size={19} />
          <span>{t("history")}</span>
        </NavLink>
      </nav>

      <div className="sidebar-spacer"></div>

      <div className="sidebar-bottom">
        <div className="sidebar-bottom-icon">
          <Sparkles size={18} />
        </div>

        <div className="sidebar-bottom-details">
          <strong>{t("aiSystem")}</strong>
          <span>{t("readyInspection")}</span>
        </div>

        <span className="status-dot"></span>
      </div>

      <div className="sidebar-footer">
        <Sun size={14} />
        <span>SolarGuard AI</span>
      </div>
    </aside>
  );
}

export default Sidebar;
