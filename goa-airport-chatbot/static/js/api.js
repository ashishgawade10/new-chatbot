/* Thin wrapper around fetch() for the Airport Assistant API. */

const ApiModule = (() => {
  const BASE = "/api";
  const TIMEOUT_MS = 20000; // hard ceiling - a request must resolve or fail within 20s,
  // never hang the UI (e.g. the typing-dots indicator) indefinitely.

  function authHeaders() {
    const token = localStorage.getItem("airport_token");
    return token ? { Authorization: `Bearer ${token}` } : {};
  }

  async function request(method, path, body) {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), TIMEOUT_MS);

    let res;
    try {
      res = await fetch(`${BASE}${path}`, {
        method,
        headers: {
          "Content-Type": "application/json",
          ...authHeaders(),
        },
        body: body !== undefined ? JSON.stringify(body) : undefined,
        signal: controller.signal,
      });
    } catch (err) {
      if (err.name === "AbortError") {
        throw new Error("The server took too long to respond. Please try again.");
      }
      throw new Error("Couldn't reach the server. Check that it's running and try again.");
    } finally {
      clearTimeout(timeoutId);
    }

    let payload = null;
    try {
      payload = await res.json();
    } catch (e) {
      payload = null;
    }

    if (!res.ok || (payload && payload.success === false)) {
      const message = (payload && payload.error && payload.error.message) || "Request failed";
      throw new Error(message);
    }
    return payload;
  }

  return {
    get: (path) => request("GET", path),
    post: (path, body) => request("POST", path, body),
    put: (path, body) => request("PUT", path, body),
    del: (path) => request("DELETE", path),
  };
})();
