import type { ApiResponse } from "@/types/api";
import { apiClient } from "@/api/client";

export interface SearchChunkResult {
  chunk_id: number;
  chunk_index: number;
  page_number: number | null;
  section_title: string | null;
  chunk_text: string;
  similarity_score: number;
  policy_id: number;
  policy_code: string;
  policy_title: string;
  policy_version: string;
  policy_category: string;
}

export interface SearchResponse {
  query: string;
  refund_request_id: number;
  top_k: number;
  results: SearchChunkResult[];
  total_results: number;
}

export interface SearchRequest {
  refund_request_id: number;
  top_k?: number;
}

export const retrievalApi = {
  search: async (payload: SearchRequest) => {
    const { data } = await apiClient.post<ApiResponse<SearchResponse>>(
      "/retrieval/search",
      payload
    );
    return data.data;
  },
};
