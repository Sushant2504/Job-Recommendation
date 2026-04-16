import React, { useMemo, useState } from "react";
import { BrowserRouter as Router, Link, Navigate, Route, Routes } from "react-router-dom";

import AuthPage from "./pages/AuthPage";
import DashboardPage from "./pages/DashboardPage";
import EmployerPage from "./pages/EmployerPage";
import JobDetailsPage from "./pages/JobDetailsPage";
import ProfilePage from "./pages/ProfilePage";

export default function MainApp() {
  const [session, setSession] = useState(() => {
    const raw = localStorage.getItem("matchflow_session");
    return raw ? JSON.parse(raw) : null;
  });

  const candidateId = session?.role === "candidate" ? session.user?.id : null;
  const employerId = session?.role === "employer" ? session.employer?.id : null;
  const title = session?.role === "employer" ? "Employer Workspace" : "Candidate Workspace";

  const logout = useMemo(
    () => () => {
      localStorage.removeItem("matchflow_session");
      setSession(null);
    },
    []
  );

  return (
    <Router future={{ v7_startTransition: true, v7_relativeSplatPath: true }}>
      <div style={styles.app}>
        <nav style={styles.nav}>
          <div>
            <p style={styles.kicker}>{title}</p>
            <h1 style={styles.brand}>MatchFlow</h1>
          </div>
          <div style={styles.links}>
            <Link to="/" style={styles.link}>Home</Link>
            <Link to="/candidate/auth" style={styles.link}>Candidate</Link>
            <Link to="/employer/auth" style={styles.link}>Employer</Link>
            {session?.role === "candidate" && <Link to="/profile" style={styles.link}>Profile</Link>}
            {session?.role === "employer" && <Link to="/employer" style={styles.link}>Workspace</Link>}
            {session && (
              <button onClick={logout} style={styles.logoutButton}>
                Logout
              </button>
            )}
          </div>
        </nav>

        <main style={styles.main}>
          <Routes>
            <Route
              path="/"
              element={
                session?.role === "employer" ? (
                  <Navigate to="/employer" replace />
                ) : session?.role === "candidate" ? (
                  <DashboardPage userId={candidateId} />
                ) : (
                  <Navigate to="/candidate/auth" replace />
                )
              }
            />
            <Route path="/candidate/auth" element={<AuthPage mode="candidate" session={session} onSessionChange={setSession} />} />
            <Route path="/employer/auth" element={<AuthPage mode="employer" session={session} onSessionChange={setSession} />} />
            <Route
              path="/profile"
              element={
                session?.role === "candidate" ? <ProfilePage userId={candidateId} /> : <Navigate to="/candidate/auth" replace />
              }
            />
            <Route
              path="/employer"
              element={
                session?.role === "employer" ? <EmployerPage employerId={employerId} session={session} onSessionChange={setSession} /> : <Navigate to="/employer/auth" replace />
              }
            />
            <Route
              path="/job/:jobId"
              element={
                session?.role === "candidate" ? <JobDetailsPage userId={candidateId} /> : <Navigate to="/candidate/auth" replace />
              }
            />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

const styles = {
  app: {
    minHeight: "100vh",
    background:
      "radial-gradient(circle at top left, #fff7e8 0%, #f3f7fb 38%, #e5eef8 100%)",
    color: "#193046",
    fontFamily: "'Segoe UI', Tahoma, Geneva, Verdana, sans-serif"
  },
  nav: {
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    padding: "24px 40px",
    borderBottom: "1px solid rgba(25, 48, 70, 0.08)",
    backgroundColor: "rgba(255,255,255,0.76)",
    backdropFilter: "blur(10px)"
  },
  kicker: {
    margin: 0,
    fontSize: "0.78rem",
    textTransform: "uppercase",
    letterSpacing: "0.16em",
    color: "#8f6c2b"
  },
  brand: {
    margin: "8px 0 0",
    fontSize: "2rem"
  },
  links: {
    display: "flex",
    gap: "18px"
  },
  link: {
    color: "#193046",
    textDecoration: "none",
    fontWeight: 700
  },
  logoutButton: {
    border: "none",
    background: "transparent",
    color: "#193046",
    fontWeight: 700,
    cursor: "pointer"
  },
  main: {
    padding: "32px 40px 48px"
  }
};
