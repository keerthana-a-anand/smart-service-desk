import React, { useState, useRef, useEffect } from "react";
import { Link } from "react-router-dom";

export default function Navbar() {
  const [servicesOpen, setServicesOpen] = useState(false);
  const dropdownRef = useRef(null);

  useEffect(() => {
    function handleClickOutside(e) {
      if (dropdownRef.current && !dropdownRef.current.contains(e.target)) {
        setServicesOpen(false);
      }
    }
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  return (
    <>
      <style>
        {`
          @keyframes gradientShift {
            0% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
          }
          .services-dropdown {
            position: absolute;
            top: calc(100% + 14px);
            left: 50%;
            transform: translateX(-50%);
            background: white;
            border-radius: 16px;
            box-shadow: 0 16px 40px rgba(0,0,0,0.16);
            padding: 12px;
            width: 300px;
            z-index: 2000;
            border: 1px solid #eef2f7;
          }
          .services-dropdown a {
            display: flex;
            align-items: center;
            gap: 14px;
            padding: 12px 14px;
            border-radius: 10px;
            text-decoration: none;
            color: #0f172a;
            transition: background 0.15s;
          }
          .services-dropdown a:hover {
            background: #f8fafc;
          }
          .svc-icon {
            width: 38px;
            height: 38px;
            border-radius: 10px;
            background: #f1f5f9;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 18px;
            flex-shrink: 0;
          }
          .svc-title {
            font-size: 14px;
            font-weight: 700;
            margin-bottom: 2px;
          }
          .svc-desc {
            font-size: 12px;
            color: #64748b;
          }
        `}
      </style>

      <nav style={styles.nav}>
        <div style={styles.logo}>Smart Service Desk</div>

        <div style={styles.rightSection}>
          <div style={styles.links}>
            <NavItem to="/" label="Home" />
            <NavItem to="/faq" label="FAQ" />
            <NavItem to="/kb" label="Knowledge Base" />

            {/* SERVICES DROPDOWN */}
            <div ref={dropdownRef} style={{ position: "relative" }}>
              <button
                onClick={() => setServicesOpen((o) => !o)}
                style={styles.servicesBtn}
              >
                Services {servicesOpen ? "▴" : "▾"}
              </button>

              {servicesOpen && (
                <div className="services-dropdown">
                  <Link to="/kb" onClick={() => setServicesOpen(false)}>
                    <div className="svc-icon">🤖</div>
                    <div>
                      <div className="svc-title">AI Knowledge Assistant</div>
                      <div className="svc-desc">Ask questions, get instant AI-powered answers</div>
                    </div>
                  </Link>

                  <Link to="/faq" onClick={() => setServicesOpen(false)}>
                    <div className="svc-icon">💬</div>
                    <div>
                      <div className="svc-title">FAQ Center</div>
                      <div className="svc-desc">Browse answers to the most common questions</div>
                    </div>
                  </Link>

                  <Link to="/login" onClick={() => setServicesOpen(false)}>
                    <div className="svc-icon">🎫</div>
                    <div>
                      <div className="svc-title">Ticket Management</div>
                      <div className="svc-desc">Raise, track, and resolve support tickets</div>
                    </div>
                  </Link>

                  <Link to="/kb" onClick={() => setServicesOpen(false)}>
                    <div className="svc-icon">📚</div>
                    <div>
                      <div className="svc-title">Knowledge Base</div>
                      <div className="svc-desc">Step-by-step guides and documentation</div>
                    </div>
                  </Link>

                  <Link to="/login" onClick={() => setServicesOpen(false)}>
                    <div className="svc-icon">🎯</div>
                    <div>
                      <div className="svc-title">Smart Ticket Routing</div>
                      <div className="svc-desc">Auto-assign tickets to the right team</div>
                    </div>
                  </Link>
                </div>
              )}
            </div>
          </div>

          <Link to="/login" style={styles.loginBtn}>
            Login
          </Link>
        </div>
      </nav>
    </>
  );
}

function NavItem({ to, label }) {
  const [hover, setHover] = useState(false);

  return (
    <Link
      to={to}
      style={{
        ...styles.link,
        opacity: hover ? 0.8 : 1,
        transform: hover ? "translateY(-1px)" : "translateY(0)",
      }}
      onMouseEnter={() => setHover(true)}
      onMouseLeave={() => setHover(false)}
    >
      {label}
    </Link>
  );
}

const styles = {
  nav: {
    width: "100%",
    position: "sticky",
    top: 0,
    zIndex: 1000,
    background:
      "linear-gradient(120deg, #020617, #0e146a, #071845, #0a0a5f, #020617)",
    backgroundSize: "300% 300%",
    animation: "gradientShift 18s linear infinite",
    color: "white",
    padding: "22px 70px",
    display: "flex",
    alignItems: "center",
    justifyContent: "space-between",
    boxShadow: "0 0 30px rgba(14,165,233,0.35)",
    borderBottom: "1px solid rgba(255,255,255,0.06)",
  },

  logo: {
    fontSize: "22px",
    fontWeight: "700",
    letterSpacing: "0.5px",
    textShadow: "0 0 10px rgba(0,0,0,0.8)",
  },

  rightSection: {
    display: "flex",
    alignItems: "center",
    gap: "36px",
  },

  links: {
    display: "flex",
    gap: "26px",
    alignItems: "center",
  },

  link: {
    color: "#e2e8f0",
    textDecoration: "none",
    fontWeight: "500",
    transition: "all 0.2s ease",
  },

  servicesBtn: {
    background: "transparent",
    border: "none",
    color: "#e2e8f0",
    fontWeight: "500",
    fontSize: "16px",
    cursor: "pointer",
    padding: 0,
    transition: "all 0.2s ease",
    fontFamily: "inherit",
  },

  loginBtn: {
    marginLeft: "auto",
    background: "linear-gradient(90deg,#22d3ee,#3b82f6)",
    color: "white",
    padding: "9px 20px",
    borderRadius: "10px",
    fontWeight: "600",
    textDecoration: "none",
    boxShadow: "0 0 10px rgba(27, 78, 217, 0.6)",
    transition: "all 0.2s ease",
  },
};