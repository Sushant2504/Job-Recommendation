import React, { useState } from "react";
import { Navigate } from "react-router-dom";
import {
  candidateLogin,
  candidateRegister,
  employerLogin,
  employerRegister,
  resetDemoData
} from "../services/client";

const candidateDefaults = { name: "", email: "", password: "", skills: "" };
const employerDefaults = { company_name: "", contact_name: "", email: "", password: "" };

export default function AuthPage({ mode, session, onSessionChange }) {
  const isCandidate = mode === "candidate";
  const [loginMode, setLoginMode] = useState(true);
  const [candidateForm, setCandidateForm] = useState(candidateDefaults);
  const [employerForm, setEmployerForm] = useState(employerDefaults);
  const [error, setError] = useState("");
  const [status, setStatus] = useState("");

  if (session?.role === mode) {
    return <Navigate to={isCandidate ? "/" : "/employer"} replace />;
  }

  function updateForm(setter) {
    return (event) => {
      const { name, value } = event.target;
      setter((current) => ({ ...current, [name]: value }));
    };
  }

  async function submitCandidate() {
    setError("");
    setStatus("");
    try {
      if (!loginMode) {
        await candidateRegister({
          name: candidateForm.name,
          email: candidateForm.email,
          password: candidateForm.password,
          skills: candidateForm.skills.split(",").map((item) => item.trim()).filter(Boolean)
        });
      }
      const response = await candidateLogin({
        email: candidateForm.email,
        password: candidateForm.password
      });
      const nextSession = {
        role: "candidate",
        access_token: response.access_token,
        user: response.user
      };
      localStorage.setItem("matchflow_session", JSON.stringify(nextSession));
      onSessionChange(nextSession);
      setStatus(loginMode ? "Signed in successfully." : "Account created successfully.");
    } catch (authError) {
      const message = authError?.message || "Candidate authentication failed.";
      if (message.includes("Complete candidate registration first")) {
        setLoginMode(false);
        setStatus("This email already has a saved draft profile. Finish signup by registering with the same email and a password.");
        return;
      }
      setError(message);
    }
  }

  async function submitEmployer() {
    setError("");
    setStatus("");
    try {
      if (!loginMode) {
        await employerRegister(employerForm);
      }
      const response = await employerLogin({
        email: employerForm.email,
        password: employerForm.password
      });
      const nextSession = {
        role: "employer",
        access_token: response.access_token,
        employer: response.employer
      };
      localStorage.setItem("matchflow_session", JSON.stringify(nextSession));
      onSessionChange(nextSession);
    } catch (authError) {
      setError(authError?.message || "Employer authentication failed. Check your credentials and try again.");
    }
  }

  async function handleResetDemo() {
    setError("");
    try {
      await resetDemoData();
      localStorage.removeItem("matchflow_session");
      onSessionChange(null);
      setCandidateForm(candidateDefaults);
      setEmployerForm(employerDefaults);
      setStatus("Demo data and saved session were cleared.");
    } catch (resetError) {
      setError(resetError?.message || "Could not reset demo data.");
    }
  }

  return (
    <div style={styles.page}>
      <section style={styles.card}>
        <p style={styles.kicker}>{isCandidate ? "Candidate access" : "Employer access"}</p>
        <h2 style={styles.title}>
          {loginMode ? "Sign in" : "Create account"} as {isCandidate ? "Candidate" : "Employer"}
        </h2>
        <p style={styles.copy}>
          {isCandidate
            ? "Your dashboard and profile now load from your own saved candidate account."
            : "Your employer workspace now uses your own saved employer account and posted jobs."}
        </p>

        {isCandidate ? (
          <div style={styles.form}>
            {!loginMode && (
              <>
                <input name="name" value={candidateForm.name} onChange={updateForm(setCandidateForm)} style={styles.input} placeholder="Full name" />
                <input name="skills" value={candidateForm.skills} onChange={updateForm(setCandidateForm)} style={styles.input} placeholder="Skills, comma separated" />
              </>
            )}
            <input name="email" value={candidateForm.email} onChange={updateForm(setCandidateForm)} style={styles.input} placeholder="Email" />
            <input name="password" type="password" value={candidateForm.password} onChange={updateForm(setCandidateForm)} style={styles.input} placeholder="Password" />
            {error && <p style={styles.error}>{error}</p>}
            {status && <p style={styles.status}>{status}</p>}
            <button onClick={submitCandidate} style={styles.primaryButton}>
              {loginMode ? "Candidate Login" : "Candidate Register"}
            </button>
          </div>
        ) : (
          <div style={styles.form}>
            {!loginMode && (
              <>
                <input name="company_name" value={employerForm.company_name} onChange={updateForm(setEmployerForm)} style={styles.input} placeholder="Company name" />
                <input name="contact_name" value={employerForm.contact_name} onChange={updateForm(setEmployerForm)} style={styles.input} placeholder="Contact name" />
              </>
            )}
            <input name="email" value={employerForm.email} onChange={updateForm(setEmployerForm)} style={styles.input} placeholder="Email" />
            <input name="password" type="password" value={employerForm.password} onChange={updateForm(setEmployerForm)} style={styles.input} placeholder="Password" />
            {error && <p style={styles.error}>{error}</p>}
            {status && <p style={styles.status}>{status}</p>}
            <button onClick={submitEmployer} style={styles.primaryButton}>
              {loginMode ? "Employer Login" : "Employer Register"}
            </button>
          </div>
        )}

        <button onClick={() => setLoginMode((current) => !current)} style={styles.secondaryButton}>
          {loginMode ? "Need an account? Register" : "Already have an account? Login"}
        </button>
        <button onClick={handleResetDemo} style={styles.resetButton}>
          Reset Demo Data
        </button>
      </section>
    </div>
  );
}

const styles = {
  page: { display: "grid", placeItems: "center", minHeight: "72vh", padding: "20px" },
  card: {
    width: "min(520px, 100%)",
    padding: "34px",
    borderRadius: "28px",
    background:
      "linear-gradient(155deg, rgba(255,255,255,0.9) 0%, rgba(244,249,255,0.85) 100%)",
    border: "1px solid rgba(26, 54, 87, 0.1)",
    boxShadow: "0 24px 50px rgba(22,54,87,0.14)",
    display: "grid",
    gap: "18px"
  },
  kicker: {
    margin: 0,
    textTransform: "uppercase",
    letterSpacing: "0.16em",
    color: "#7a5a19",
    fontSize: "0.75rem",
    fontWeight: 700
  },
  title: { margin: 0, fontSize: "1.75rem", letterSpacing: "-0.01em", color: "#133a5d" },
  copy: { margin: 0, color: "#4f6880", lineHeight: 1.7 },
  form: { display: "grid", gap: "14px" },
  input: {
    padding: "13px 15px",
    borderRadius: "12px",
    border: "1px solid #c6d6e6",
    backgroundColor: "rgba(255,255,255,0.92)",
    color: "#14385b"
  },
  primaryButton: {
    padding: "12px 20px",
    borderRadius: "999px",
    border: "none",
    background: "linear-gradient(130deg, #1f4f77, #113452)",
    color: "white",
    cursor: "pointer",
    fontWeight: 700
  },
  secondaryButton: {
    padding: "11px 18px",
    borderRadius: "999px",
    border: "1px solid #9cb3c9",
    backgroundColor: "rgba(255,255,255,0.8)",
    color: "#204969",
    cursor: "pointer",
    fontWeight: 600
  },
  resetButton: {
    padding: "11px 18px",
    borderRadius: "999px",
    border: "1px solid #dfb8c1",
    backgroundColor: "#fff4f6",
    color: "#8b1e3f",
    cursor: "pointer",
    fontWeight: 600
  },
  error: {
    margin: 0,
    color: "#8b1e3f",
    padding: "10px 12px",
    borderRadius: "10px",
    backgroundColor: "#fdecef"
  },
  status: {
    margin: 0,
    color: "#1f633d",
    padding: "10px 12px",
    borderRadius: "10px",
    backgroundColor: "#e8f5ee"
  }
};
