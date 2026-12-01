const TOKEN_STORAGE_KEY = "arth_access_token";

export function getStoredToken() {
  return window.localStorage.getItem(TOKEN_STORAGE_KEY);
}

export function setStoredToken(token) {
  if (token) {
    window.localStorage.setItem(TOKEN_STORAGE_KEY, token);
  } else {
    window.localStorage.removeItem(TOKEN_STORAGE_KEY);
  }
}

export function attachInterceptors(client) {
  client.interceptors.request.use(
    (config) => {
      const token = getStoredToken();
      if (token) {
        config.headers.Authorization = `Bearer ${token}`;
      }
      return config;
    },
    (error) => Promise.reject(error)
  );

  client.interceptors.response.use(
    (response) => response.data,
    (error) => {
      const status = error.response?.status ?? 0;
      const requestUrl = error.config?.url ?? "";
      const isAuthCredentialCall =
        requestUrl.includes("/api/auth/login") ||
        requestUrl.includes("/api/auth/register");

      if (status === 401 && !isAuthCredentialCall) {
        setStoredToken(null);
        window.dispatchEvent(new CustomEvent("arth:unauthorized"));
      }

      const apiError = error.response?.data?.error;
      const validationDetails = Array.isArray(apiError?.details)
        ? apiError.details.map((d) => d.message).join("; ")
        : null;

      const normalized = {
        status,
        code: apiError?.code ?? "NETWORK_ERROR",
        message:
          validationDetails ||
          apiError?.message ||
          error.message ||
          "An unexpected error occurred",
        details: apiError?.details ?? null,
      };
      return Promise.reject(normalized);
    }
  );
}
