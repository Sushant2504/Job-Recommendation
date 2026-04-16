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
          <div style={styles.contentShell}>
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
          </div>
        </main>
      </div>
    </Router>
  );
}

const styles = {
  app: {
    minHeight: "100vh",
    background:
      "radial-gradient(circle at 8% 8%, #fff8db 0%, #edf5ff 34%, #e0edff 68%, #d4e4ff 100%)",
    color: "#102a43",
    fontFamily: "'Segoe UI', Tahoma, Geneva, Verdana, sans-serif",
    position: "relative"
  },
  nav: {
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    padding: "20px 36px",
    borderBottom: "1px solid rgba(16,42,67,0.1)",
    backgroundColor: "rgba(255,255,255,0.72)",
    backdropFilter: "blur(14px)",
    position: "sticky",
    top: 0,
    zIndex: 20
  },
  kicker: {
    margin: 0,
    fontSize: "0.75rem",
    textTransform: "uppercase",
    letterSpacing: "0.18em",
    color: "#7d5b18",
    fontWeight: 700
  },
  brand: {
    margin: "6px 0 0",
    fontSize: "2rem",
    letterSpacing: "-0.02em"
  },
  links: {
    display: "flex",
    gap: "12px",
    alignItems: "center",
    flexWrap: "wrap",
    justifyContent: "flex-end"
  },
  link: {
    color: "#163657",
    textDecoration: "none",
    fontWeight: 700,
    padding: "10px 14px",
    borderRadius: "999px",
    backgroundColor: "rgba(255,255,255,0.62)",
    border: "1px solid rgba(22,54,87,0.12)"
  },
  logoutButton: {
    border: "1px solid rgba(22,54,87,0.18)",
    background: "linear-gradient(135deg, #f4f8ff, #ffffff)",
    color: "#163657",
    fontWeight: 700,
    cursor: "pointer",
    borderRadius: "999px",
    padding: "10px 14px"
  },
  main: {
    padding: "30px 28px 48px"
  },
  contentShell: {
    width: "min(1120px, 100%)",
    margin: "0 auto"
  }
};
