// src/pages/Profile.jsx

import React, { useState } from "react";
import { updateProfile } from "../services/api";

const Profile = () => {
  const [form, setForm] = useState({
    name: "",
    email: "",
    skills: ""
  });

  const handleChange = (e) => {
    setForm({
      ...form,
      [e.target.name]: e.target.value
    });
  };

  const handleSubmit = () => {
    fetch("http://localhost:8000/candidate/profile", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        user_id: 1,
        ...form
      })
    })
      .then(res => res.json())
      .then(() => alert("Profile Updated"))
      .catch(err => console.error(err));
  };

  return (
    <div style={styles.container}>
      <h2>Profile</h2>

      <input
        name="name"
        placeholder="Name"
        onChange={handleChange}
      />

      <input
        name="email"
        placeholder="Email"
        onChange={handleChange}
      />

      <input
        name="skills"
        placeholder="Skills (comma separated)"
        onChange={handleChange}
      />

      <button onClick={handleSubmit}>Update</button>
    </div>
  );
};

const styles = {
  container: {
    padding: "20px"
  }
};

export default Profile;