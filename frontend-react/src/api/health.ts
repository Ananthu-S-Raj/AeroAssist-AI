import type { ApiResponse } from "@/types/api";
import { apiClient } from "@/api/client";

export interface HealthResponse {
  status: string;
  application: string;
  version: string;
  database: string;
}

export const healthApi = {
  check: async () => {
    const { data } = await apiClient.get<ApiResponse<HealthResponse>>(
      "/health"
    );
    return data.data;
  },
};
