import React, { useEffect, useState } from "react";

import RecommendationFeed from "../components/RecommendationFeed";
import { getNotifications } from "../services/client";

export default function DashboardPage({ userId }) {
  const [notifications, setNotifications] = useState([]);

  useEffect(() => {
    getNotifications(userId)
      .then(setNotifications)
      .catch(() => setNotifications([]));
  }, [userId]);

  return (
    <div style={styles.page}>
      <section style={styles.hero}>
        <div>
          <p style={styles.kicker}>Daily recommendation feed</p>
          <h2 style={styles.title}>Your ranked jobs now update from a full candidate profile vector</h2>
          <p style={styles.body}>
            Resume text, manual skills, location preferences, salary expectations, experience
            level, application history, and explicit feedback all shape the match score.
          </p>
        </div>
        <div style={styles.alertBadge}>
          <strong style={{ fontSize: "2rem" }}>{notifications.length}</strong>
          <span>recent alerts</span>
        </div>
      </section>

      {notifications.length > 0 && (
        <section style={styles.notificationSection}>
          <h3 style={{ margin: 0 }}>Notification Inbox</h3>
          {notifications.slice(0, 3).map((item) => (
            <div key={item.id} style={styles.notificationCard}>
              <strong style={{ textTransform: "capitalize" }}>{item.channel}</strong>
              <p style={{ margin: "8px 0 0" }}>{item.message}</p>
            </div>
          ))}
        </section>
      )}

      <RecommendationFeed userId={userId} />
    </div>
  );
}

const styles = {
  page: {
    display: "grid",
    gap: "24px"
  },
  hero: {
    display: "flex",
    justifyContent: "space-between",
    gap: "24px",
    padding: "32px",
    borderRadius: "28px",
    background: "linear-gradient(135deg, #0f2f4f 0%, #2c5f90 52%, #3f77ab 100%)",
    color: "white",
    alignItems: "center",
    boxShadow: "0 24px 52px rgba(13, 42, 72, 0.3)"
  },
  kicker: {
    margin: 0,
    textTransform: "uppercase",
    letterSpacing: "0.16em",
    fontSize: "0.75rem",
    opacity: 0.88
  },
  title: {
    margin: "10px 0",
    maxWidth: "700px",
    fontSize: "2rem",
    lineHeight: 1.15
  },
  body: {
    margin: 0,
    maxWidth: "720px",
    lineHeight: 1.6,
    opacity: 0.92
  },
  alertBadge: {
    minWidth: "140px",
    padding: "20px",
    borderRadius: "22px",
    backgroundColor: "rgba(255,255,255,0.16)",
    border: "1px solid rgba(255,255,255,0.24)",
    textAlign: "center",
    display: "grid",
    gap: "6px",
    boxShadow: "inset 0 0 0 1px rgba(255,255,255,0.12)"
  },
  notificationSection: {
    display: "grid",
    gap: "12px"
  },
  notificationCard: {
    padding: "16px 18px",
    borderRadius: "16px",
    background:
      "linear-gradient(135deg, rgba(255,255,255,0.88), rgba(241,247,255,0.86))",
    border: "1px solid rgba(19,58,93,0.12)",
    boxShadow: "0 10px 24px rgba(19,58,93,0.08)"
  }
};
