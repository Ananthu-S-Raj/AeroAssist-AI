import type { ApiResponse, PaginatedData } from "@/types/api";
import { apiClient } from "@/api/client";

export interface RefundResponse {
  id: number;
  request_id: string;
  passenger_name: string;
  email: string;
  pnr: string;
  ticket_number: string;
  route_origin: string;
  route_destination: string;
  status: string;
  readiness_state: string;
  payment_method: string;
  comments: string | null;
  created_at: string;
  updated_at: string;
  validation_result: unknown | null;
  refund_calculation: unknown | null;
  ai_assessment: unknown | null;
}

export interface RefundCreateRequest {
  passenger_name: string;
  email: string;
  phone?: string;
  pnr: string;
  ticket_number: string;
  route_origin: string;
  route_destination: string;
  cancellation_reason: string;
  payment_method: string;
  comments?: string;
  submitted_by?: string;
}

export interface RefundUpdateRequest {
  payment_method?: string;
  comments?: string;
}

export interface RefundValidationRequest {
  requested_by?: string;
}

export const refundsApi = {
  list: async () => {
    const { data } = await apiClient.get<ApiResponse<PaginatedData<RefundResponse>>>(
      "/refunds"
    );
    return data.data;
  },

  getById: async (id: number) => {
    const { data } = await apiClient.get<ApiResponse<RefundResponse>>(
      `/refunds/${id}`
    );
    return data.data;
  },

  create: async (payload: RefundCreateRequest) => {
    const { data } = await apiClient.post<ApiResponse<RefundResponse>>(
      "/refunds",
      payload
    );
    return data.data;
  },

  update: async (id: number, payload: RefundUpdateRequest) => {
    const { data } = await apiClient.put<ApiResponse<RefundResponse>>(
      `/refunds/${id}`,
      payload
    );
    return data.data;
  },

  validate: async (id: number, payload?: RefundValidationRequest) => {
    const { data } = await apiClient.post<ApiResponse<unknown>>(
      `/refunds/${id}/validate`,
      payload ?? {}
    );
    return data.data;
  },
};
