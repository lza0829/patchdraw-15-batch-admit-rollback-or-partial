const BASE = "/api";

async function req(path, opts) {
  const r = await fetch(BASE + path, {
    headers: { "Content-Type": "application/json" },
    ...opts,
  });
  if (!r.ok) {
    const t = await r.text();
    throw new Error(t || r.statusText);
  }
  return r.json();
}

export const api = {
  devices: () => req("/devices"),
  versions: () => req("/versions"),
  jobs: () => req("/jobs"),
  chunks: (jobId) => req(jobId ? `/chunks?job_id=${encodeURIComponent(jobId)}` : "/chunks"),
  staging: () => req("/staging"),
  policies: () => req("/policies"),
  setPolicy: (key, value) =>
    req("/policies", { method: "POST", body: JSON.stringify({ key, value }) }),
  events: () => req("/events"),
  versionCompare: () => req("/version-compare"),
  verify: () => req("/verify"),
  advanceChunk: (jobId) => req(`/jobs/${jobId}/advance-chunk`, { method: "POST" }),
  setResume: (jobId, policy) =>
    req(`/jobs/${jobId}/resume-policy`, {
      method: "POST",
      body: JSON.stringify({ policy }),
    }),
  voidJob: (jobId) => req(`/jobs/${jobId}/void`, { method: "POST" }),
};
