import apiClient from "../../../services/api";

export const dashboardService = {
  async getStats() {
    const res = await apiClient.get("/api/dashboard/stats");
    return res.data;
  },
};
