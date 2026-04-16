import React, { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";

import FeedbackActions from "../components/FeedbackActions";
import { getJobDetails, getSimilarJobs } from "../services/client";

export default function JobDetailsPage({ userId }) {
  const { jobId } = useParams();
  const [job, setJob] = useState(null);
  const [similarJobs, setSimilarJobs] = useState([]);

  useEffect(() => {
    getJobDetails(jobId).then(setJob);
    getSimilarJobs(jobId).then((data) => setSimilarJobs(data.similar_jobs || []));
  }, [jobId]);

  if (!job) {
    return <p>Loading job details...</p>;
  }

  return (
    <div style={styles.page}>
      <section style={styles.hero}>
        <div>
          <p style={styles.meta}>{job.company}</p>
          <h2 style={styles.title}>{job.title}</h2>
          <p style={styles.meta}>
            {job.location} · {job.experience_level} level
          </p>
        </div>
        <FeedbackActions userId={userId} jobId={Number(jobId)} />
      </section>

      <section style={styles.section}>
        <h3>Job Snapshot</h3>
        <p style={styles.description}>{job.description}</p>
        <p>
          <strong>Required skills:</strong> {job.required_skills.join(", ") || "Not provided"}
        </p>
        <p>
          <strong>Salary:</strong> {job.salary ? `₹${job.salary}` : "Not specified"}
        </p>
      </section>

      <section style={styles.section}>
        <h3>Similar Jobs</h3>
        <div style={styles.grid}>
          {similarJobs.map((item) => (
            <Link key={item.job_id} to={`/job/${item.job_id}`} style={styles.card}>
              <strong>{item.title}</strong>
              <span>{item.company}</span>
              <span>{item.match_percentage}% similar</span>
              <p>{item.explanation}</p>
            </Link>
          ))}
          {similarJobs.length === 0 && <p>No similar jobs available yet.</p>}
        </div>
      </section>
    </div>
  );
}

const styles = {
  page: {
    display: "grid",
    gap: "20px"
  },
  hero: {
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    gap: "24px",
    padding: "30px",
    borderRadius: "26px",
    background: "linear-gradient(145deg, rgba(255,255,255,0.9), rgba(240,246,255,0.86))",
    border: "1px solid rgba(19,58,93,0.12)",
    boxShadow: "0 18px 34px rgba(19,58,93,0.1)"
  },
  title: {
    margin: "6px 0",
    fontSize: "2rem",
    color: "#123a5c"
  },
  meta: {
    margin: 0,
    color: "#4d6478",
    fontWeight: 500
  },
  section: {
    padding: "24px",
    borderRadius: "20px",
    background: "linear-gradient(145deg, rgba(255,255,255,0.9), rgba(245,249,255,0.85))",
    border: "1px solid rgba(19,58,93,0.11)"
  },
  description: {
    lineHeight: 1.7
  },
  grid: {
    display: "grid",
    gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))",
    gap: "14px"
  },
  card: {
    display: "grid",
    gap: "6px",
    padding: "16px",
    borderRadius: "16px",
    background: "linear-gradient(145deg, #f8fbff, #edf4fc)",
    color: "#193046",
    textDecoration: "none",
    border: "1px solid rgba(25,48,70,0.11)"
  }
};
