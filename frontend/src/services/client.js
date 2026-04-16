const BASE_URL = process.env.REACT_APP_API_URL || "http://127.0.0.1:8000";

async function request(path, options = {}) {
  const auth = localStorage.getItem("matchflow_session");
  const parsedAuth = auth ? JSON.parse(auth) : null;
  const headers = {
    ...(options.headers || {}),
    ...(parsedAuth?.access_token ? { Authorization: `Bearer ${parsedAuth.access_token}` } : {})
  };
  let response;
  try {
    response = await fetch(`${BASE_URL}${path}`, { ...options, headers });
  } catch (error) {
    throw new Error(
      "Cannot connect to the backend. Make sure http://localhost:8000 is running, then try again."
    );
  }
  if (!response.ok) {
    const errorText = await response.text();
    try {
      const parsed = JSON.parse(errorText);
      throw new Error(parsed.detail || "Request failed");
    } catch {
      throw new Error(errorText || "Request failed");
    }
  }
  return response.json();
}

export function candidateRegister(payload) {
  return request("/auth/candidate/register", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
}

export function candidateLogin(payload) {
  return request("/auth/candidate/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
}

export function employerRegister(payload) {
  return request("/auth/employer/register", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
}

export function employerLogin(payload) {
  return request("/auth/employer/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
}

export function resetDemoData() {
  return request("/dev/reset-demo-data", {
    method: "POST"
  });
}

export function getRecommendations(userId, forceRefresh = false) {
  return request(`/recommend/${userId}?force_refresh=${forceRefresh}`);
}

export function getCandidateProfile(userId) {
  return request(`/candidate/${userId}/profile`);
}

export function saveCandidateProfile(userId, payload) {
  return request(`/candidate/${userId}/profile`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
}

export function uploadResume(userId, file) {
  const formData = new FormData();
  formData.append("resume", file);
  return request(`/candidate/${userId}/resume`, {
    method: "POST",
    body: formData
  });
}

export function updateNotificationPreferences(userId, payload) {
  return request(`/notifications/${userId}/preferences`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
}

export function getNotifications(userId) {
  return request(`/notifications/${userId}`);
}

export function sendFeedback(payload) {
  return request("/feedback/", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
}

export function getJobDetails(jobId) {
  return request(`/jobs/${jobId}`);
}

export function getSimilarJobs(jobId) {
  return request(`/jobs/${jobId}/similar`);
}

export function createEmployer(payload) {
  return request("/employer/", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
}

export function postJob(payload) {
  return request("/jobs/", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
}

export function getEmployerProfile(employerId) {
  return request(`/employer/${employerId}/profile`);
}

export function saveEmployerProfile(employerId, payload) {
  return request(`/employer/${employerId}/profile`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
}

export function getEmployerMatches(employerId, jobId, filters = {}) {
  const params = new URLSearchParams();
  Object.entries(filters).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== "") {
      params.set(key, value);
    }
  });
  return request(`/employer/${employerId}/jobs/${jobId}/matches?${params.toString()}`);
}

export function reachOutToCandidate(payload) {
  return request("/employer/reach-out", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
}
