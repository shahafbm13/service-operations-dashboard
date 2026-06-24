const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...options?.headers },
    ...options,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: response.statusText }));
    throw new Error(error.detail || 'Request failed');
  }

  return response.json();
}

export const api = {
  getIssues: (params: Record<string, string> = {}) => {
    const query = new URLSearchParams(params).toString();
    return request<import('../types').Issue[]>(`/issues${query ? `?${query}` : ''}`);
  },

  getIssue: (id: number) => request<import('../types').Issue>(`/issues/${id}`),

  getSummary: () => request<import('../types').IssueSummary>('/issues/summary'),

  getTopPriority: (limit = 5) =>
    request<import('../types').Issue[]>(`/issues/top-priority?limit=${limit}`),

  updateStatus: (id: number, status: string) =>
    request<import('../types').Issue>(`/issues/${id}/status`, {
      method: 'PATCH',
      body: JSON.stringify({ status }),
    }),
};
