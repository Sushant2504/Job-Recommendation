import React, { useState } from "react";

import { sendFeedback } from "../services/client";

export default function FeedbackActions({ userId, jobId, onSubmitted }) {
  const [selected, setSelected] = useState("");

  async function submit(feedback) {
    await sendFeedback({ user_id: userId, job_id: jobId, feedback });
    setSelected(feedback);
    if (onSubmitted) {
      onSubmitted();
    }
  }

  return (
    <div style={styles.row}>
      <button
        style={{ ...styles.button, ...(selected === "interested" ? styles.primary : {}) }}
        onClick={() => submit("interested")}
      >
        Interested
      </button>
      <button
        style={{ ...styles.button, ...(selected === "not_interested" ? styles.muted : {}) }}
        onClick={() => submit("not_interested")}
      >
        Not Interested
      </button>
    </div>
  );
}

const styles = {
  row: {
    display: "flex",
    gap: "10px",
    flexWrap: "wrap"
  },
  button: {
    padding: "10px 14px",
    borderRadius: "999px",
    border: "1px solid #9db4c8",
    backgroundColor: "rgba(255,255,255,0.88)",
    cursor: "pointer",
    fontWeight: 600
  },
  primary: {
    background: "linear-gradient(130deg, #1f4f77, #113452)",
    borderColor: "#123a5b",
    color: "white"
  },
  muted: {
    backgroundColor: "#e8eef5"
  }
};
