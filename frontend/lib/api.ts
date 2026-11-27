import axios from "axios";

export const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export const api = axios.create({
  baseURL: API_URL,
  headers: { "Content-Type": "application/json" },
});

// Attach JWT from localStorage to every request (client-side only)
api.interceptors.request.use((config) => {
  if (typeof window !== "undefined") {
    const token = localStorage.getItem("mg_token");
    if (token) config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Redirect to login on 401
api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (typeof window !== "undefined" && err?.response?.status === 401) {
      localStorage.removeItem("mg_token");
      localStorage.removeItem("mg_user");
      if (!window.location.pathname.includes("/login")) {
        window.location.href = "/login";
      }
    }
    return Promise.reject(err);
  }
);

/**
 * Fetches an authenticated file (report PDF, processed/original video, image)
 * as a blob and returns an object URL. Plain <a href> / <video src> / window.open
 * calls against API routes don't carry the JWT header, so protected file
 * downloads/playback must go through here instead.
 */
export async function fetchAuthedBlobUrl(path: string): Promise<string> {
  const res = await api.get(path, { responseType: "blob" });
  return URL.createObjectURL(res.data);
}

/** Fetches an authenticated file and immediately triggers a browser download / new tab. */
export async function downloadAuthedFile(path: string, filename?: string) {
  const url = await fetchAuthedBlobUrl(path);
  if (filename) {
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
  } else {
    window.open(url, "_blank");
  }
  // Revoke after a delay so the download/tab has time to actually start using it
  setTimeout(() => URL.revokeObjectURL(url), 30_000);
}
