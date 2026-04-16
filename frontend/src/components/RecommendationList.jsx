// src/components/RecommendationList.jsx

import React, { useEffect, useState } from "react";
import JobCard from "./JobCard";
import { getRecommendations } from "../services/api";

const RecommendationList = () => {
  const [jobs, setJobs] = useState([]);

  const userId = 1; // Replace with logged-in user

useEffect(() => {
  getRecommendations(userId)
    .then(data => setJobs(data))
    .catch(err => console.error(err));
}, []);

  return (
    <div>
      <h2>Recommended Jobs</h2>
      {jobs.length === 0 ? (
        <p>No recommendations found</p>
      ) : (
        jobs.map(job => <JobCard key={job.job_id} job={job} />)
      )}
    </div>
  );
};

export default RecommendationList;