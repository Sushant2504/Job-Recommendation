import React, { useEffect, useState } from "react";

import RecommendationCard from "./RecommendationCard";
import { getRecommendations } from "../services/client";

export default function RecommendationFeed({ userId }) {
  const [state, setState] = useState({
    generated_at: null,
    refreshed: false,
    recommendations: []
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function load(forceRefresh = false) {
    setLoading(true);
    setError("");
    try {
      const response = await getRecommendations(userId, forceRefresh);
      setState(response);
    } catch (fetchError) {
      setState({
        generated_at: null,
        refreshed: false,
        recommendations: []
      });
      setError(
        "Recommendation service is currently unavailable. Make sure the backend is running on http://localhost:8000."
      );
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load(false);
  }, [userId]);

  return (
    <section style={styles.section}>
      <div style={styles.header}>
        <div>
          <h3 style={{ margin: 0 }}>Recommended Jobs</h3>
          <p style={styles.caption}>
            {state.refreshed
              ? "Freshly rebuilt from your latest profile inputs."
              : "Loaded from the current daily recommendation snapshot."}
          </p>
        </div>
        <button style={styles.button} onClick={() => load(true)}>
          Refresh Feed
        </button>
      </div>

      {loading && <p>Loading recommendations...</p>}

      {!loading && error && <p style={styles.error}>{error}</p>}

      {!loading && state.recommendations.length === 0 && (
        <p>No recommendations yet. Save your profile to generate the first ranked feed.</p>
      )}

      <div style={styles.list}>
        {state.recommendations.map((job) => (
          <RecommendationCard
            key={job.job_id}
            job={job}
            userId={userId}
            onFeedbackSubmitted={() => load(true)}
          />
        ))}
      </div>
    </section>
  );
}

const styles = {
  section: {
    padding: "24px",
    borderRadius: "24px",
    background:
      "linear-gradient(145deg, rgba(255,255,255,0.9), rgba(240,247,255,0.85))",
    border: "1px solid rgba(19,58,93,0.12)",
    boxShadow: "0 16px 34px rgba(19,58,93,0.09)",
    display: "grid",
    gap: "18px"
  },
  header: {
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    gap: "16px"
  },
  caption: {
    margin: "6px 0 0",
    color: "#4f6780"
  },
  button: {
    padding: "12px 18px",
    borderRadius: "999px",
    border: "1px solid #8da8c0",
    backgroundColor: "rgba(255,255,255,0.84)",
    color: "#204969",
    cursor: "pointer",
    fontWeight: 700
  },
  list: {
    display: "grid",
    gap: "14px"
  },
  error: {
    margin: 0,
    color: "#8b1e3f",
    backgroundColor: "#fdecef",
    borderRadius: "14px",
    padding: "12px 14px"
  }
};
