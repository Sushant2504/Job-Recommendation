// src/services/api.js

const BASE_URL = process.env.REACT_APP_API_URL || "http://127.0.0.1:8000";

// 🔐 AUTH APIs
export const registerUser = async (data) => {
  const res = await fetch(`${BASE_URL}/auth/register`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(data),
  });

  return res.json();
};

export const loginUser = async (data) => {
  const res = await fetch(`${BASE_URL}/auth/login`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(data),
  });

  return res.json();
};


// 📊 RECOMMENDATION APIs
export const getRecommendations = async (userId) => {
  const res = await fetch(`${BASE_URL}/recommend/${userId}`);
  return res.json();
};


// 👍 FEEDBACK API
export const sendFeedback = async (data) => {
  const res = await fetch(`${BASE_URL}/feedback/`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(data),
  });

  return res.json();
};


// 💼 JOB APIs
export const getJobDetails = async (jobId) => {
  const res = await fetch(`${BASE_URL}/jobs/${jobId}`);
  return res.json();
};

export const getSimilarJobs = async (jobId) => {
  const res = await fetch(`${BASE_URL}/jobs/${jobId}/similar`);
  return res.json();
};


// 👤 PROFILE API
export const updateProfile = async (data) => {
  const res = await fetch(`${BASE_URL}/candidate/profile`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(data),
  });

  return res.json();
};

const getAuthHeaders = () => {
  const token = localStorage.getItem("token");

  return {
    "Content-Type": "application/json",
    ...(token && { Authorization: `Bearer ${token}` })
  };
};