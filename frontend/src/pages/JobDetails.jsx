// src/pages/JobDetails.jsx

import React, { useEffect, useState } from "react";
import { getJobDetails, getSimilarJobs } from "../services/api";

const JobDetails = ({ jobId }) => {
  const [job, setJob] = useState(null);
  const [similarJobs, setSimilarJobs] = useState([]);

 useEffect(() => {
  getJobDetails(jobId).then(setJob);
  getSimilarJobs(jobId).then(data => setSimilarJobs(data.similar_jobs || []));
}, [jobId]);

    // Fetch similar jobs
    fetch(`http://localhost:8000/jobs/${jobId}/similar`)
      .then(res => res.json())
      .then(data => setSimilarJobs(data.similar_jobs || []));
  }, [jobId]);

  if (!job) return <p>Loading...</p>;

  return (
    <div style={styles.container}>
      <h2>{job.title}</h2>
      <p><b>Company:</b> {job.company}</p>
      <p>{job.description}</p>

      <h3>Similar Jobs</h3>
      {similarJobs.length === 0 ? (
        <p>No similar jobs found</p>
      ) : (
        similarJobs.map(j => (
          <div key={j.job_id} style={styles.card}>
            {j.title}
          </div>
        ))
      )}
    </div>
  );
};

const styles = {
  container: {
    padding: "20px"
  },
  card: {
    border: "1px solid #ccc",
    margin: "5px",
    padding: "10px"
  }
};

export default JobDetails;