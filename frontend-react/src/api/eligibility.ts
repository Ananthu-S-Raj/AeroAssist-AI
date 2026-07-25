import type { ApiResponse } from "@/types/api";
import { apiClient } from "@/api/client";

export interface PolicyReference {
  policy_code: string;
  policy_title: string;
  section: string;
  rule_summary: string;
  chunk_id: number | null;
  similarity_score: number | null;
  page: number | null;
  version: string | null;
}

export interface ProcessingMetadata {
  model: string;
  embedding_model: string;
  prompt_version: string;
  retrieval_top_k: number;
  retrieved_chunks: number;
  processing_time_ms: number;
}

export interface EligibilityResponse {
  eligibility: string;
  confidence: number;
  reasoning: string;
  reasonings: string[];
  policy_references: PolicyReference[];
  missing_information: string[];
  next_action: string;
  ai_mode: string;
  processing_metadata: ProcessingMetadata | null;
}

export interface EligibilityRequest {
  refund_request_id: number;
  top_k?: number;
}

export const eligibilityApi = {
  assess: async (payload: EligibilityRequest) => {
    const { data } = await apiClient.post<ApiResponse<EligibilityResponse>>(
      "/eligibility/assess",
      payload
    );
    return data.data;
  },
};
