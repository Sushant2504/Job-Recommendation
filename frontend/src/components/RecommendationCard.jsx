import React from "react";
import { Link } from "react-router-dom";

import FeedbackActions from "./FeedbackActions";

export default function RecommendationCard({ job, userId, onFeedbackSubmitted }) {
  return (
    <article style={styles.card}>
      <div style={styles.topRow}>
        <div>
          <div style={styles.titleRow}>
            <h4 style={{ margin: 0 }}>{job.title}</h4>
            <span style={styles.pill}>{job.match_percentage}% match</span>
            <span style={styles.badge}>{job.match_label}</span>
          </div>
          <p style={styles.meta}>
            {job.company} · {job.location}
          </p>
          <p style={styles.reason}>{job.explanation}</p>
          <p style={styles.salary}>{job.salary ? `Salary: ₹${job.salary}` : "Salary not listed"}</p>
        </div>
        <Link to={`/job/${job.job_id}`} style={styles.link}>
          View Job
        </Link>
      </div>

      <FeedbackActions userId={userId} jobId={job.job_id} onSubmitted={onFeedbackSubmitted} />
    </article>
  );
}

const styles = {
  card: {
    padding: "18px 20px",
    borderRadius: "18px",
    backgroundColor: "#f9fbff",
    border: "1px solid rgba(25, 48, 70, 0.08)",
    display: "grid",
    gap: "16px"
  },
  topRow: {
    display: "flex",
    justifyContent: "space-between",
    gap: "18px",
    alignItems: "flex-start"
  },
  titleRow: {
    display: "flex",
    gap: "12px",
    flexWrap: "wrap",
    alignItems: "center"
  },
  pill: {
    padding: "6px 12px",
    borderRadius: "999px",
    backgroundColor: "#e7f0fb",
    color: "#204969",
    fontWeight: 700
  },
  badge: {
    padding: "6px 12px",
    borderRadius: "999px",
    backgroundColor: "#eef5df",
    color: "#496221",
    fontWeight: 700
  },
  meta: {
    margin: "8px 0 6px",
    color: "#587185"
  },
  reason: {
    margin: "8px 0",
    lineHeight: 1.6
  },
  salary: {
    margin: 0,
    color: "#6a7f91"
  },
  link: {
    textDecoration: "none",
    color: "#204969",
    fontWeight: 700
  }
};
