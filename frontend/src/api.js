import axios from "axios";

export const SESSION_KEY = "resume_scanner_session";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://127.0.0.1:8000",
  timeout: 120000, // large resume batches can take a while to analyze
});

function getToken() {
  try {
    return JSON.parse(localStorage.getItem(SESSION_KEY) || "null")?.token || null;
  } catch {
    return null;
  }
}

// Attach the JWT to every request.
api.interceptors.request.use((config) => {
  const token = getToken();
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

// An expired or invalid token ends the session and returns the user to the login page.
api.interceptors.response.use(
  (response) => response,
  (err) => {
    const isAuthCall = err?.config?.url?.startsWith("/api/auth/");
    if (err?.response?.status === 401 && !isAuthCall) {
      localStorage.removeItem(SESSION_KEY);
      if (window.location.pathname !== "/login") window.location.assign("/login");
    }
    return Promise.reject(err);
  }
);

// Converts FastAPI error payloads into a readable message.
export function errorMessage(err) {
  const detail = err?.response?.data?.detail;
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) return detail.map((d) => d.msg).join("; ");
  if (err?.response) return `Server error (HTTP ${err.response.status}).`;
  return "Cannot reach the backend. Make sure uvicorn is running on port 8000.";
}

export const authApi = {
  register: (name, email, password) =>
    api.post("/api/auth/register", { name, email, password }).then((r) => r.data),
  login: (email, password) => api.post("/api/auth/login", { email, password }).then((r) => r.data),
  logout: () => api.post("/api/auth/logout").then((r) => r.data),
};

export const jobsApi = {
  list: () => api.get("/api/jobs").then((r) => r.data),
  create: (data) => api.post("/api/jobs", data).then((r) => r.data),
  remove: (id) => api.delete(`/api/jobs/${id}`).then((r) => r.data),
  ranking: (id, params) => api.get(`/api/jobs/${id}/ranking`, { params }).then((r) => r.data),
  upload: (id, files, onProgress) => {
    const form = new FormData();
    files.forEach((f) => form.append("files", f));
    return api
      .post(`/api/jobs/${id}/resumes`, form, {
        onUploadProgress: (e) => onProgress?.(Math.round((e.loaded * 100) / (e.total || 1))),
      })
      .then((r) => r.data);
  },
};

export const candidatesApi = {
  get: (id) => api.get(`/api/candidates/${id}`).then((r) => r.data),
  setStatus: (id, status) => api.patch(`/api/candidates/${id}/status`, { status }).then((r) => r.data),
  remove: (id) => api.delete(`/api/candidates/${id}`).then((r) => r.data),
};

export const statsApi = {
  get: () => api.get("/api/stats").then((r) => r.data),
};
