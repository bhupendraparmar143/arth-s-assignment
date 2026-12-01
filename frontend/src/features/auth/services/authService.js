import apiClient from "../../../services/api";

export const authService = {
  async register(payload) {
    const res = await apiClient.post("/api/auth/register", payload);
    return res.data;
  },

  async login(payload) {
    const res = await apiClient.post("/api/auth/login", payload);
    return res.data;
  },

  async logout() {
    const res = await apiClient.post("/api/auth/logout");
    return res.data;
  },

  async getMe() {
    const res = await apiClient.get("/api/auth/me");
    return res.data;
  },

  async updateProfile(payload) {
    const res = await apiClient.patch("/api/users/me", payload);
    return res.data;
  },

  async searchUsers(search = "") {
    const res = await apiClient.get("/api/users", {
      params: search ? { search } : {},
    });
    return res.data;
  },
};
