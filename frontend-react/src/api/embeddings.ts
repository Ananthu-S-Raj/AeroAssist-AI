import type { ApiResponse } from "@/types/api";
import { apiClient } from "@/api/client";

export interface EmbeddingStatusResponse {
  policy_id: number;
  embedding_status: string;
  vector_count: number;
  last_embedded_at: string | null;
}

export interface EmbeddingGenerateResponse {
  policy_id: number;
  vectors_generated: number;
}

export const embeddingsApi = {
  generate: async (policyId: number) => {
    const { data } = await apiClient.post<ApiResponse<EmbeddingGenerateResponse>>(
      `/policies/${policyId}/embeddings`
    );
    return data.data;
  },

  delete: async (policyId: number) => {
    const { data } = await apiClient.delete<ApiResponse<{ message: string }>>(
      `/policies/${policyId}/embeddings`
    );
    return data.data;
  },

  status: async (policyId: number) => {
    const { data } = await apiClient.get<ApiResponse<EmbeddingStatusResponse>>(
      `/policies/${policyId}/embeddings/status`
    );
    return data.data;
  },
};
