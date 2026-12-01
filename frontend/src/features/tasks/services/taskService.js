import apiClient from "../../../services/api";

export const taskService = {
  async listProjectTasks(projectId) {
    const res = await apiClient.get(`/api/projects/${projectId}/tasks`);
    return res.data;
  },

  async searchTasks(params = {}) {
    const res = await apiClient.get("/api/tasks", { params });
    return res.data;
  },

  async getTask(taskId) {
    const res = await apiClient.get(`/api/tasks/${taskId}`);
    return res.data;
  },

  async createTask(projectId, payload) {
    const res = await apiClient.post(`/api/projects/${projectId}/tasks`, payload);
    return res.data;
  },

  async updateTask(taskId, payload) {
    const res = await apiClient.put(`/api/tasks/${taskId}`, payload);
    return res.data;
  },

  async patchTask(taskId, payload) {
    const res = await apiClient.patch(`/api/tasks/${taskId}`, payload);
    return res.data;
  },

  async deleteTask(taskId) {
    await apiClient.delete(`/api/tasks/${taskId}`);
  },
};
