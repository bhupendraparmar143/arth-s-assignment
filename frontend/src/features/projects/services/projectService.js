import apiClient from "../../../services/api";

export const projectService = {
  async listProjects() {
    const res = await apiClient.get("/api/projects");
    return res.data;
  },

  async getProject(projectId) {
    const res = await apiClient.get(`/api/projects/${projectId}`);
    return res.data;
  },

  async createProject(payload) {
    const res = await apiClient.post("/api/projects", payload);
    return res.data;
  },

  async updateProject(projectId, payload) {
    const res = await apiClient.put(`/api/projects/${projectId}`, payload);
    return res.data;
  },

  async deleteProject(projectId) {
    await apiClient.delete(`/api/projects/${projectId}`);
  },

  async getProjectActivity(projectId, limit = 20) {
    const res = await apiClient.get(`/api/projects/${projectId}/activity`, {
      params: { limit },
    });
    return res.data;
  },
};
