const SESSION_STORAGE_KEY = "customer-service-demo-session-id";

function createSessionId() {
  return `demo-session-${Date.now().toString(36)}`;
}

export function getSessionContext() {
  const existing = window.localStorage.getItem(SESSION_STORAGE_KEY);
  const sessionId = existing || createSessionId();

  if (!existing) {
    window.localStorage.setItem(SESSION_STORAGE_KEY, sessionId);
  }

  return {
    sessionId,
    userId: "demo-user",
  };
}
