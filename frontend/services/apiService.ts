
import { SearchResponse } from "../types";

export const API_BASE_URL = 'http://127.0.0.1:8000';

export const apiService = {
  /**
   * GET /health
   */
  checkHealth: async (): Promise<boolean> => {
    try {
      const response = await fetch(`${API_BASE_URL}/health`, {
        method: 'GET',
        headers: { 'Accept': 'application/json' }
      });
      return response.ok;
    } catch (e) {
      return false;
    }
  },

  /**
   * POST /search?k={k}
   */
  search: async (imageFile: File, k: number = 24): Promise<SearchResponse> => {
    const formData = new FormData();
    formData.append('file', imageFile);

    const response = await fetch(`${API_BASE_URL}/search?k=${k}`, {
      method: 'POST',
      body: formData,
      headers: {
        'Accept': 'application/json'
      }
    });

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({ detail: response.statusText }));
      throw new Error(errorData.detail || `Observatory Error: ${response.statusText}`);
    }

    return response.json();
  }
};
