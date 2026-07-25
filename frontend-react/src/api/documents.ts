import type { ApiResponse, PaginatedData } from "@/types/api";
import { apiClient } from "@/api/client";

export interface DocumentMetadata {
  id: number;
  refund_request_id: number;
  document_type: string;
  original_filename: string;
  stored_filename: string;
  storage_path: string;
  mime_type: string;
  file_size: number;
  sha256_hash: string;
  upload_status: string;
  validation_status: string;
  uploaded_at: string;
  uploaded_by: string;
  notes: string | null;
}

export const documentsApi = {
  list: async (refundId: number) => {
    const { data } = await apiClient.get<
      ApiResponse<PaginatedData<DocumentMetadata>>
    >(`/refunds/${refundId}/documents`);
    return data.data;
  },

  getById: async (refundId: number, documentId: number) => {
    const { data } = await apiClient.get<ApiResponse<DocumentMetadata>>(
      `/refunds/${refundId}/documents/${documentId}`
    );
    return data.data;
  },

  upload: async (
    refundId: number,
    file: File,
    documentType: string,
    uploadedBy: string,
    notes?: string
  ) => {
    const formData = new FormData();
    formData.append("file", file);
    formData.append("document_type", documentType);
    formData.append("uploaded_by", uploadedBy);
    if (notes) formData.append("notes", notes);

    const { data } = await apiClient.post<ApiResponse<DocumentMetadata>>(
      `/refunds/${refundId}/documents`,
      formData,
      { headers: { "Content-Type": "multipart/form-data" } }
    );
    return data.data;
  },

  delete: async (refundId: number, documentId: number) => {
    const { data } = await apiClient.delete<ApiResponse<{ message: string }>>(
      `/refunds/${refundId}/documents/${documentId}`
    );
    return data.data;
  },
};
