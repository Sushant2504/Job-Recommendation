// src/pages/Dashboard.jsx

import React from "react";
import RecommendationList from "../components/RecommendationList";

const Dashboard = () => {
  return (
    <div style={styles.container}>
      <h1>Dashboard</h1>
      <RecommendationList />
    </div>
  );
};

const styles = {
  container: {
    padding: "20px"
  }
};

export default Dashboard;