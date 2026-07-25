import type { ApiResponse } from "@/types/api";
import { apiClient } from "@/api/client";

export interface PolicyChunkResponse {
  id: number;
  policy_document_id: number;
  chunk_index: number;
  page_number: number | null;
  section_title: string | null;
  chunk_text: string;
  character_count: number;
  token_estimate: number;
  chunk_hash: string;
  created_at: string;
}

export interface PolicyChunkListResponse {
  items: PolicyChunkResponse[];
  total: number;
}

export const knowledgeApi = {
  ingest: async (policyId: number) => {
    const { data } = await apiClient.post<ApiResponse<PolicyChunkListResponse>>(
      `/policies/${policyId}/chunks/ingest`
    );
    return data.data;
  },

  listChunks: async (policyId: number) => {
    const { data } = await apiClient.get<ApiResponse<PolicyChunkListResponse>>(
      `/policies/${policyId}/chunks`
    );
    return data.data;
  },

  getChunk: async (policyId: number, chunkId: number) => {
    const { data } = await apiClient.get<ApiResponse<PolicyChunkResponse>>(
      `/policies/${policyId}/chunks/${chunkId}`
    );
    return data.data;
  },

  deleteChunks: async (policyId: number) => {
    const { data } = await apiClient.delete<ApiResponse<{ message: string }>>(
      `/policies/${policyId}/chunks`
    );
    return data.data;
  },
};
