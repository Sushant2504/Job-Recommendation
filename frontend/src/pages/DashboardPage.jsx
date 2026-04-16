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
    padding: "28px",
    borderRadius: "24px",
    background: "linear-gradient(135deg, #16324f, #2e5b87)",
    color: "white",
    alignItems: "center"
  },
  kicker: {
    margin: 0,
    textTransform: "uppercase",
    letterSpacing: "0.14em",
    fontSize: "0.78rem",
    opacity: 0.85
  },
  title: {
    margin: "10px 0",
    maxWidth: "700px",
    fontSize: "2rem"
  },
  body: {
    margin: 0,
    maxWidth: "720px",
    lineHeight: 1.6,
    opacity: 0.92
  },
  alertBadge: {
    minWidth: "140px",
    padding: "18px",
    borderRadius: "20px",
    backgroundColor: "rgba(255,255,255,0.14)",
    textAlign: "center",
    display: "grid",
    gap: "6px"
  },
  notificationSection: {
    display: "grid",
    gap: "12px"
  },
  notificationCard: {
    padding: "16px 18px",
    borderRadius: "16px",
    backgroundColor: "rgba(255,255,255,0.75)",
    border: "1px solid rgba(25,48,70,0.08)"
  }
};
