import type { ApiResponse, PaginatedData } from "@/types/api";
import { apiClient } from "@/api/client";

export interface PolicyMetadata {
  id: number;
  policy_code: string;
  title: string;
  description: string | null;
  category: string;
  version: string;
  status: string;
  effective_date: string;
  uploaded_at: string;
  uploaded_by: string;
  original_filename: string;
  stored_filename: string;
  storage_path: string;
  mime_type: string;
  file_size: number;
  sha256_hash: string;
  notes: string | null;
  knowledge_base_status: string | null;
  chunk_count: number | null;
  embedding_status: string | null;
  last_indexed_at: string | null;
}

export interface PolicyUpdateRequest {
  title?: string;
  description?: string;
  category?: string;
  notes?: string;
}

export const policiesApi = {
  list: async () => {
    const { data } = await apiClient.get<
      ApiResponse<PaginatedData<PolicyMetadata>>
    >("/policies");
    return data.data;
  },

  getById: async (id: number) => {
    const { data } = await apiClient.get<ApiResponse<PolicyMetadata>>(
      `/policies/${id}`
    );
    return data.data;
  },

  create: async (
    file: File,
    policyCode: string,
    title: string,
    category: string,
    version: string,
    effectiveDate: string,
    uploadedBy: string,
    description?: string,
    notes?: string
  ) => {
    const formData = new FormData();
    formData.append("file", file);
    formData.append("policy_code", policyCode);
    formData.append("title", title);
    formData.append("category", category);
    formData.append("version", version);
    formData.append("effective_date", effectiveDate);
    formData.append("uploaded_by", uploadedBy);
    if (description) formData.append("description", description);
    if (notes) formData.append("notes", notes);

    const { data } = await apiClient.post<ApiResponse<PolicyMetadata>>(
      "/policies",
      formData,
      { headers: { "Content-Type": "multipart/form-data" } }
    );
    return data.data;
  },

  update: async (id: number, payload: PolicyUpdateRequest) => {
    const { data } = await apiClient.put<ApiResponse<PolicyMetadata>>(
      `/policies/${id}`,
      payload
    );
    return data.data;
  },

  delete: async (id: number) => {
    const { data } = await apiClient.delete<ApiResponse<{ message: string }>>(
      `/policies/${id}`
    );
    return data.data;
  },

  activate: async (id: number) => {
    const { data } = await apiClient.patch<ApiResponse<PolicyMetadata>>(
      `/policies/${id}/activate`
    );
    return data.data;
  },

  archive: async (id: number) => {
    const { data } = await apiClient.patch<ApiResponse<PolicyMetadata>>(
      `/policies/${id}/archive`
    );
    return data.data;
  },
};
