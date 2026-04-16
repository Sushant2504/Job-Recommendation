import React, { useEffect, useState } from "react";

import {
  getCandidateProfile,
  saveCandidateProfile,
  updateNotificationPreferences,
  uploadResume
} from "../services/client";

const defaultForm = {
  name: "",
  email: "",
  skills: "",
  preferred_locations: "",
  salary_expectation: "",
  experience_level: "mid",
  availability: "open",
  profile_summary: "",
  resume_text: "",
  notification_email_opt_in: false,
  notification_push_opt_in: false
};

export default function ProfilePage({ userId }) {
  const [form, setForm] = useState(defaultForm);
  const [resumeFile, setResumeFile] = useState(null);
  const [status, setStatus] = useState("");

  useEffect(() => {
    getCandidateProfile(userId)
      .then((profile) =>
        setForm({
          name: profile.name || "",
          email: profile.email || "",
          skills: (profile.skills || []).join(", "),
          preferred_locations: (profile.preferred_locations || []).join(", "),
          salary_expectation: profile.salary_expectation || "",
          experience_level: profile.experience_level || "mid",
          availability: profile.availability || "open",
          profile_summary: profile.profile_summary || "",
          resume_text: profile.resume_text || "",
          notification_email_opt_in: profile.notification_email_opt_in || false,
          notification_push_opt_in: profile.notification_push_opt_in || false
        })
      )
      .catch(() => setForm(defaultForm));
  }, [userId]);

  function handleChange(event) {
    const { name, value, type, checked } = event.target;
    setForm((current) => ({
      ...current,
      [name]: type === "checkbox" ? checked : value
    }));
  }

  async function handleSave() {
    const payload = {
      name: form.name,
      email: form.email,
      skills: form.skills.split(",").map((item) => item.trim()).filter(Boolean),
      preferred_locations: form.preferred_locations
        .split(",")
        .map((item) => item.trim())
        .filter(Boolean),
      salary_expectation: form.salary_expectation ? Number(form.salary_expectation) : null,
      experience_level: form.experience_level,
      availability: form.availability,
      profile_summary: form.profile_summary,
      resume_text: form.resume_text,
      notification_email_opt_in: form.notification_email_opt_in,
      notification_push_opt_in: form.notification_push_opt_in
    };

    await saveCandidateProfile(userId, payload);
    await updateNotificationPreferences(userId, {
      email_opt_in: form.notification_email_opt_in,
      push_opt_in: form.notification_push_opt_in
    });
    setStatus("Profile saved successfully.");
  }

  async function handleResumeUpload() {
    if (!resumeFile) {
      setStatus("Choose a PDF, DOCX, or text resume first.");
      return;
    }
    const updated = await uploadResume(userId, resumeFile);
    setForm((current) => ({
      ...current,
      skills: (updated.skills || []).join(", "),
      resume_text: updated.resume_text || current.resume_text
    }));
    setStatus("Resume uploaded and recommendation inputs refreshed.");
  }

  return (
    <div style={styles.page}>
      <section style={styles.header}>
        <div>
          <p style={styles.kicker}>Candidate profile vector</p>
          <h2 style={styles.title}>Control the inputs that drive your match feed</h2>
        </div>
        {status && <div style={styles.status}>{status}</div>}
      </section>

      <section style={styles.card}>
        <div style={styles.grid}>
          <label style={styles.field}>
            <span>Name</span>
            <input name="name" value={form.name} onChange={handleChange} style={styles.input} />
          </label>
          <label style={styles.field}>
            <span>Email</span>
            <input name="email" value={form.email} onChange={handleChange} style={styles.input} />
          </label>
          <label style={styles.field}>
            <span>Manual skills</span>
            <input
              name="skills"
              value={form.skills}
              onChange={handleChange}
              style={styles.input}
              placeholder="Python, React, SQL"
            />
          </label>
          <label style={styles.field}>
            <span>Preferred locations</span>
            <input
              name="preferred_locations"
              value={form.preferred_locations}
              onChange={handleChange}
              style={styles.input}
              placeholder="Bangalore, Remote"
            />
          </label>
          <label style={styles.field}>
            <span>Salary expectation</span>
            <input
              name="salary_expectation"
              type="number"
              value={form.salary_expectation}
              onChange={handleChange}
              style={styles.input}
            />
          </label>
          <label style={styles.field}>
            <span>Experience level</span>
            <select
              name="experience_level"
              value={form.experience_level}
              onChange={handleChange}
              style={styles.input}
            >
              <option value="intern">Intern</option>
              <option value="junior">Junior</option>
              <option value="mid">Mid</option>
              <option value="senior">Senior</option>
              <option value="lead">Lead</option>
            </select>
          </label>
          <label style={styles.field}>
            <span>Availability</span>
            <select
              name="availability"
              value={form.availability}
              onChange={handleChange}
              style={styles.input}
            >
              <option value="open">Open to work</option>
              <option value="interviewing">Interviewing</option>
              <option value="limited">Limited availability</option>
              <option value="unavailable">Unavailable</option>
            </select>
          </label>
        </div>

        <label style={styles.field}>
          <span>Profile summary</span>
          <textarea
            name="profile_summary"
            value={form.profile_summary}
            onChange={handleChange}
            rows="3"
            style={styles.textarea}
            placeholder="Short candidate summary for employer talent alerts."
          />
        </label>

        <label style={styles.field}>
          <span>Resume text</span>
          <textarea
            name="resume_text"
            value={form.resume_text}
            onChange={handleChange}
            rows="8"
            style={styles.textarea}
            placeholder="Paste resume content here or upload a file below."
          />
        </label>

        <div style={styles.resumeRow}>
          <input type="file" accept=".pdf,.docx,.txt" onChange={(event) => setResumeFile(event.target.files?.[0])} />
          <button onClick={handleResumeUpload} style={styles.secondaryButton}>
            Upload Resume
          </button>
        </div>

        <div style={styles.toggleRow}>
          <label style={styles.checkbox}>
            <input
              type="checkbox"
              name="notification_email_opt_in"
              checked={form.notification_email_opt_in}
              onChange={handleChange}
            />
            Email notifications for new matching jobs
          </label>
          <label style={styles.checkbox}>
            <input
              type="checkbox"
              name="notification_push_opt_in"
              checked={form.notification_push_opt_in}
              onChange={handleChange}
            />
            Push notifications for new matching jobs
          </label>
        </div>

        <button onClick={handleSave} style={styles.primaryButton}>
          Save Profile
        </button>
      </section>
    </div>
  );
}

const styles = {
  page: {
    display: "grid",
    gap: "20px"
  },
  header: {
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    gap: "16px"
  },
  kicker: {
    margin: 0,
    textTransform: "uppercase",
    letterSpacing: "0.16em",
    color: "#7a5a19",
    fontSize: "0.75rem",
    fontWeight: 700
  },
  title: {
    margin: "8px 0 0",
    fontSize: "1.9rem",
    color: "#123958"
  },
  status: {
    padding: "12px 16px",
    borderRadius: "999px",
    backgroundColor: "#e9f7ef",
    color: "#23603b",
    border: "1px solid #b9deca"
  },
  card: {
    padding: "24px",
    borderRadius: "24px",
    background:
      "linear-gradient(155deg, rgba(255,255,255,0.9), rgba(240,246,255,0.86))",
    border: "1px solid rgba(19,58,93,0.12)",
    boxShadow: "0 16px 32px rgba(19,58,93,0.09)",
    display: "grid",
    gap: "18px"
  },
  grid: {
    display: "grid",
    gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))",
    gap: "16px"
  },
  field: {
    display: "grid",
    gap: "8px"
  },
  input: {
    padding: "12px 14px",
    borderRadius: "12px",
    border: "1px solid #c8d8e8",
    backgroundColor: "rgba(255,255,255,0.9)"
  },
  textarea: {
    padding: "14px",
    borderRadius: "14px",
    border: "1px solid #c8d8e8",
    resize: "vertical",
    backgroundColor: "rgba(255,255,255,0.9)"
  },
  resumeRow: {
    display: "flex",
    gap: "12px",
    flexWrap: "wrap",
    alignItems: "center"
  },
  toggleRow: {
    display: "flex",
    gap: "18px",
    flexWrap: "wrap"
  },
  checkbox: {
    display: "flex",
    gap: "10px",
    alignItems: "center"
  },
  primaryButton: {
    width: "fit-content",
    padding: "12px 20px",
    borderRadius: "999px",
    border: "none",
    background: "linear-gradient(130deg, #1f4f77, #113452)",
    color: "white",
    cursor: "pointer",
    fontWeight: 700
  },
  secondaryButton: {
    padding: "10px 18px",
    borderRadius: "999px",
    border: "1px solid #9db0c1",
    backgroundColor: "rgba(255,255,255,0.84)",
    color: "#204969",
    cursor: "pointer",
    fontWeight: 700
  }
};
