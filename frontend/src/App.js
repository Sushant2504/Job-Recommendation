// src/App.js

import React from "react";
import { BrowserRouter as Router, Routes, Route, Link, Navigate } from "react-router-dom";

// Pages
import Dashboard from "./pages/Dashboard";
import JobDetails from "./pages/JobDetails";
import Profile from "./pages/Profile";

// Optional: Future Auth Pages
// import Login from "./pages/Login";

function App() {
  return (
    <Router future={{ v7_startTransition: true, v7_relativeSplatPath: true }}>
      <div style={styles.container}>
        
        {/* 🔝 NAVBAR */}
        <nav style={styles.navbar}>
          <h2>Job Portal</h2>
          <div>
            <Link to="/" style={styles.link}>Dashboard</Link>
            <Link to="/profile" style={styles.link}>Profile</Link>
          </div>
        </nav>

        {/* 📄 ROUTES */}
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/job/:jobId" element={<JobDetails />} />
          <Route path="/profile" element={<Profile />} />

          {/* Future Auth */}
          {/* <Route path="/login" element={<Login />} /> */}

          {/* ❌ Fallback Route */}
          <Route path="*" element={<Navigate to="/" />} />
        </Routes>

      </div>
    </Router>
  );
}

const styles = {
  container: {
    fontFamily: "Arial, sans-serif"
  },
  navbar: {
    display: "flex",
    justifyContent: "space-between",
    padding: "15px",
    background: "#282c34",
    color: "white"
  },
  link: {
    margin: "0 10px",
    color: "white",
    textDecoration: "none",
    fontWeight: "bold"
  }
};

export default App;