// src/components/FeedbackButtons.jsx

import React from "react";
import { sendFeedback } from "../services/api";

const send = (type) => {
  sendFeedback({
    user_id: userId,
    job_id: jobId,
    feedback: type
  })
    .then(() => alert("Feedback sent"))
    .catch(err => console.error(err));
};
const FeedbackButtons = ({ jobId }) => {
  const userId = 1; // Replace with auth user

  const sendFeedback = (type) => {
    fetch("http://localhost:8000/feedback/", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        user_id: userId,
        job_id: jobId,
        feedback: type
      })
    })
      .then(res => res.json())
      .then(data => alert("Feedback sent"))
      .catch(err => console.error(err));
  };

  return (
    <div>
      <button onClick={() => sendFeedback("interested")}>
        👍 Interested
      </button>

      <button onClick={() => sendFeedback("not_interested")}>
        👎 Not Interested
      </button>
    </div>
  );
};

export default FeedbackButtons;