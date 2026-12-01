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
      const normalized = {
        status: error.response?.status ?? 0,
        code: error.response?.data?.error?.code ?? "NETWORK_ERROR",
        message:
          error.response?.data?.error?.message ??
          error.message ??
          "An unexpected error occurred",
        details: error.response?.data?.error?.details ?? null,
      };
      return Promise.reject(normalized);
    }
  );
}
