import React, { useEffect, useState } from "react";

import {
  getEmployerMatches,
  getEmployerProfile,
  postJob,
  reachOutToCandidate,
  saveEmployerProfile
} from "../services/client";

const defaultEmployer = {
  company_name: "Acme Labs",
  contact_name: "Hiring Manager",
  email: "hiring@acme.com"
};

const defaultJob = {
  title: "",
  company: "Acme Labs",
  description: "",
  location: "Remote",
  salary: "",
  experience_level: "mid",
  required_skills: ""
};

const defaultFilters = {
  min_match_score: 0,
  experience_level: "",
  location: "",
  availability: "",
  limit: 10,
  sort_by: "match_score",
  descending: true
};

export default function EmployerPage({ employerId, session, onSessionChange }) {
  const [employer, setEmployer] = useState(session?.employer || null);
  const [employerForm, setEmployerForm] = useState(defaultEmployer);
  const [jobForm, setJobForm] = useState(defaultJob);
  const [job, setJob] = useState(null);
  const [filters, setFilters] = useState(defaultFilters);
  const [matches, setMatches] = useState([]);
  const [status, setStatus] = useState("");

  useEffect(() => {
    if (!employerId) {
      return;
    }
    getEmployerProfile(employerId)
      .then((profile) => {
        setEmployer(profile);
        setEmployerForm({
          company_name: profile.company_name || "",
          contact_name: profile.contact_name || "",
          email: profile.email || ""
        });
      })
      .catch(() => null);
  }, [employerId]);

  function handleEmployerChange(event) {
    const { name, value } = event.target;
    setEmployerForm((current) => ({ ...current, [name]: value }));
  }

  function handleJobChange(event) {
    const { name, value } = event.target;
    setJobForm((current) => ({ ...current, [name]: value }));
  }

  function handleFilterChange(event) {
    const { name, value, type, checked } = event.target;
    setFilters((current) => ({
      ...current,
      [name]: type === "checkbox" ? checked : value
    }));
  }

  async function handleSaveEmployerProfile() {
    if (!employerId) {
      return;
    }
    const updatedEmployer = await saveEmployerProfile(employerId, {
      company_name: employerForm.company_name,
      contact_name: employerForm.contact_name,
      email: employerForm.email
    });
    setEmployer(updatedEmployer);
    if (onSessionChange) {
      const raw = localStorage.getItem("matchflow_session");
      const parsed = raw ? JSON.parse(raw) : null;
      const nextSession = { ...parsed, employer: updatedEmployer };
      localStorage.setItem("matchflow_session", JSON.stringify(nextSession));
      onSessionChange(nextSession);
    }
    setStatus("Employer profile saved successfully.");
  }

  async function handlePostJob() {
    if (!employerId) {
      setStatus("Login as employer first.");
      return;
    }
    const createdJob = await postJob({
      employer_id: employerId,
      title: jobForm.title,
      company: jobForm.company,
      description: jobForm.description,
      location: jobForm.location,
      salary: jobForm.salary ? Number(jobForm.salary) : null,
      experience_level: jobForm.experience_level,
      required_skills: jobForm.required_skills.split(",").map((item) => item.trim()).filter(Boolean)
    });
    setJob(createdJob);
    setStatus(`Job posted and Talent Alerts generated for ${createdJob.title}.`);
    const response = await getEmployerMatches(employerId, createdJob.id, defaultFilters);
    setMatches(response.candidates || []);
  }

  async function handleLoadMatches() {
    if (!job) {
      setStatus("Post a job first to load matched candidates.");
      return;
    }
    const response = await getEmployerMatches(employerId, job.id, filters);
    setMatches(response.candidates || []);
  }

  async function handleReachOut(candidateId) {
    if (!employerId || !job) {
      return;
    }
    await reachOutToCandidate({
      employer_id: employerId,
      candidate_id: candidateId,
      job_id: job.id,
      channel: "email",
      message: `Hello, your profile looks like a strong match for ${job.title} at ${job.company}.`
    });
    setStatus("Reach Out recorded successfully.");
  }

  return (
    <div style={styles.page}>
      <section style={styles.hero}>
        <div>
          <p style={styles.kicker}>Employer workspace</p>
          <h2 style={styles.title}>Post jobs and review AI-matched candidates instantly</h2>
          <p style={styles.copy}>
            Each new job surfaces a ranked Talent Alert with profile summaries, match scores,
            filters, sorting, and a direct Reach Out action.
          </p>
        </div>
        {status && <div style={styles.status}>{status}</div>}
      </section>

      <section style={styles.card}>
        <div style={styles.row}>
          <h3 style={{ margin: 0 }}>Employer Profile</h3>
          <button onClick={handleSaveEmployerProfile} style={styles.secondaryButton}>
            Save Employer Profile
          </button>
        </div>
        <div style={styles.grid}>
          <input name="company_name" value={employerForm.company_name} onChange={handleEmployerChange} style={styles.input} placeholder="Company name" />
          <input name="contact_name" value={employerForm.contact_name} onChange={handleEmployerChange} style={styles.input} placeholder="Contact name" />
          <input name="email" value={employerForm.email} onChange={handleEmployerChange} style={styles.input} placeholder="Employer email" />
        </div>
      </section>

      <section style={styles.card}>
        <h3>Post New Job</h3>
        <div style={styles.grid}>
          <input name="title" value={jobForm.title} onChange={handleJobChange} style={styles.input} placeholder="Job title" />
          <input name="company" value={jobForm.company} onChange={handleJobChange} style={styles.input} placeholder="Company" />
          <input name="location" value={jobForm.location} onChange={handleJobChange} style={styles.input} placeholder="Location" />
          <input name="salary" value={jobForm.salary} onChange={handleJobChange} style={styles.input} placeholder="Salary" />
          <select name="experience_level" value={jobForm.experience_level} onChange={handleJobChange} style={styles.input}>
            <option value="intern">Intern</option>
            <option value="junior">Junior</option>
            <option value="mid">Mid</option>
            <option value="senior">Senior</option>
            <option value="lead">Lead</option>
          </select>
          <input
            name="required_skills"
            value={jobForm.required_skills}
            onChange={handleJobChange}
            style={styles.input}
            placeholder="Required skills, comma separated"
          />
        </div>
        <textarea
          name="description"
          value={jobForm.description}
          onChange={handleJobChange}
          style={styles.textarea}
          rows="5"
          placeholder="Job description"
        />
        <button onClick={handlePostJob} style={styles.primaryButton}>
          Post Job And Generate Talent Alert
        </button>
      </section>

      <section style={styles.card}>
        <div style={styles.row}>
          <h3 style={{ margin: 0 }}>Talent Alert Filters</h3>
          <button onClick={handleLoadMatches} style={styles.secondaryButton}>
            Refresh Matches
          </button>
        </div>
        <div style={styles.grid}>
          <input
            name="min_match_score"
            type="number"
            value={filters.min_match_score}
            onChange={handleFilterChange}
            style={styles.input}
            placeholder="Minimum match score"
          />
          <input
            name="limit"
            type="number"
            value={filters.limit}
            onChange={handleFilterChange}
            style={styles.input}
            placeholder="Top N candidates"
          />
          <select name="experience_level" value={filters.experience_level} onChange={handleFilterChange} style={styles.input}>
            <option value="">All experience levels</option>
            <option value="intern">Intern</option>
            <option value="junior">Junior</option>
            <option value="mid">Mid</option>
            <option value="senior">Senior</option>
            <option value="lead">Lead</option>
          </select>
          <input name="location" value={filters.location} onChange={handleFilterChange} style={styles.input} placeholder="Filter by location" />
          <select name="availability" value={filters.availability} onChange={handleFilterChange} style={styles.input}>
            <option value="">All availability</option>
            <option value="open">Open to work</option>
            <option value="interviewing">Interviewing</option>
            <option value="limited">Limited availability</option>
            <option value="unavailable">Unavailable</option>
          </select>
          <select name="sort_by" value={filters.sort_by} onChange={handleFilterChange} style={styles.input}>
            <option value="match_score">Match score</option>
            <option value="experience">Experience</option>
            <option value="location">Location</option>
            <option value="availability">Availability</option>
          </select>
          <label style={styles.checkbox}>
            <input type="checkbox" name="descending" checked={filters.descending} onChange={handleFilterChange} />
            Descending sort
          </label>
        </div>
      </section>

      <section style={styles.card}>
        <h3>Matched Candidates</h3>
        <div style={styles.list}>
          {matches.map((candidate) => (
            <div key={candidate.candidate_id} style={styles.matchCard}>
              <div>
                <div style={styles.row}>
                  <strong>{candidate.candidate_name}</strong>
                  <span style={styles.pill}>{candidate.match_score}% match</span>
                  <span style={styles.secondaryPill}>{candidate.match_label}</span>
                </div>
                <p style={styles.meta}>
                  {candidate.experience_level} · {candidate.availability} · {candidate.location_preferences.join(", ")}
                </p>
                <p style={styles.meta}>{candidate.email}</p>
                <p>{candidate.profile_summary || candidate.explanation}</p>
                <p style={styles.meta}>{candidate.explanation}</p>
              </div>
              <button onClick={() => handleReachOut(candidate.candidate_id)} style={styles.primaryButton}>
                Reach Out
              </button>
            </div>
          ))}
          {matches.length === 0 && <p>No matched candidates yet. Post a job or adjust filters.</p>}
        </div>
      </section>
    </div>
  );
}

const styles = {
  page: { display: "grid", gap: "24px" },
  hero: {
    display: "flex",
    justifyContent: "space-between",
    gap: "24px",
    padding: "30px",
    borderRadius: "28px",
    background: "linear-gradient(135deg, #304a20 0%, #4f7330 48%, #6d8f42 100%)",
    color: "white",
    alignItems: "center",
    boxShadow: "0 26px 50px rgba(41, 64, 25, 0.26)"
  },
  kicker: { margin: 0, textTransform: "uppercase", letterSpacing: "0.16em", fontSize: "0.75rem", opacity: 0.88 },
  title: { margin: "10px 0", fontSize: "2rem" },
  copy: { margin: 0, maxWidth: "760px", lineHeight: 1.6, opacity: 0.92 },
  status: {
    padding: "12px 16px",
    borderRadius: "18px",
    backgroundColor: "rgba(255,255,255,0.18)",
    border: "1px solid rgba(255,255,255,0.25)"
  },
  card: {
    padding: "24px",
    borderRadius: "24px",
    background:
      "linear-gradient(160deg, rgba(255,255,255,0.9), rgba(243,249,237,0.86))",
    border: "1px solid rgba(49,79,30,0.12)",
    boxShadow: "0 16px 34px rgba(47, 71, 27, 0.09)",
    display: "grid",
    gap: "16px"
  },
  grid: { display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))", gap: "14px" },
  input: {
    padding: "12px 14px",
    borderRadius: "12px",
    border: "1px solid #c8d8b9",
    backgroundColor: "rgba(255,255,255,0.9)"
  },
  textarea: {
    padding: "14px",
    borderRadius: "14px",
    border: "1px solid #c8d8b9",
    resize: "vertical",
    backgroundColor: "rgba(255,255,255,0.9)"
  },
  primaryButton: {
    width: "fit-content",
    padding: "12px 18px",
    borderRadius: "999px",
    border: "none",
    background: "linear-gradient(135deg, #355623, #27431a)",
    color: "white",
    cursor: "pointer",
    fontWeight: 700
  },
  secondaryButton: {
    padding: "10px 18px",
    borderRadius: "999px",
    border: "1px solid #adc29c",
    backgroundColor: "rgba(255,255,255,0.8)",
    color: "#314f1e",
    cursor: "pointer",
    fontWeight: 700
  },
  row: { display: "flex", justifyContent: "space-between", gap: "12px", alignItems: "center" },
  list: { display: "grid", gap: "14px" },
  matchCard: {
    display: "flex",
    justifyContent: "space-between",
    gap: "16px",
    alignItems: "flex-start",
    padding: "18px",
    borderRadius: "18px",
    background:
      "linear-gradient(135deg, rgba(248,252,242,0.95), rgba(240,247,231,0.95))",
    border: "1px solid rgba(49,79,30,0.14)"
  },
  meta: { margin: "6px 0", color: "#5f6f52" },
  pill: {
    padding: "6px 12px",
    borderRadius: "999px",
    backgroundColor: "#dceac7",
    color: "#314f1e",
    fontWeight: 700
  },
  secondaryPill: {
    padding: "6px 12px",
    borderRadius: "999px",
    backgroundColor: "#eef3e1",
    color: "#4e5e2d",
    fontWeight: 700
  },
  checkbox: { display: "flex", gap: "10px", alignItems: "center" }
};
