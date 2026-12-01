import apiClient from "../../../services/api";

export const memberService = {
  async listMembers(projectId) {
    const res = await apiClient.get(`/api/projects/${projectId}/members`);
    return res.data;
  },

  async addMember(projectId, payload) {
    const res = await apiClient.post(`/api/projects/${projectId}/members`, payload);
    return res.data;
  },

  async removeMember(projectId, userId) {
    await apiClient.delete(`/api/projects/${projectId}/members/${userId}`);
  },
};
