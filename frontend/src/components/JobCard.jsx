// src/components/JobCard.jsx

import React from "react";
import FeedbackButtons from "./FeedbackButtons";

const JobCard = ({ job }) => {
  return (
    <div style={styles.card}>
      <h3>{job.title}</h3>
      <p><b>Match:</b> {job.match_percentage}%</p>
      <p>{job.reason}</p>

      <FeedbackButtons jobId={job.job_id} />
    </div>
  );
};

const styles = {
  card: {
    border: "1px solid #ccc",
    padding: "15px",
    margin: "10px 0",
    borderRadius: "8px"
  }
};

export default JobCard;