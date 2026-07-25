import { createBrowserRouter, Navigate } from "react-router-dom";
import { AppLayout } from "@/components/layout/AppLayout";
import { NotFoundPage } from "@/components/shared/NotFoundPage";
import { DashboardPage } from "@/features/refunds/pages/DashboardPage";
import { RefundsListPage } from "@/features/refunds/pages/RefundsListPage";
import { RefundDetailPage } from "@/features/refunds/pages/RefundDetailPage";
import { DocumentsPage } from "@/features/documents/pages/DocumentsPage";
import { PoliciesPage } from "@/features/policies/pages/PoliciesPage";
import { KnowledgePage } from "@/features/knowledge/pages/KnowledgePage";
import { EmbeddingsPage } from "@/features/embeddings/pages/EmbeddingsPage";
import { EligibilityPage } from "@/features/eligibility/pages/EligibilityPage";
import { RetrievalPage } from "@/features/retrieval/pages/RetrievalPage";
import { HomePage } from "@/features/refunds/pages/HomePage";

export const router = createBrowserRouter([
  {
    path: "/",
    element: <AppLayout />,
    children: [
      { index: true, element: <Navigate to="/dashboard" replace /> },
      { path: "dashboard", element: <DashboardPage /> },
      { path: "home", element: <HomePage /> },
      { path: "refunds", element: <RefundsListPage /> },
      { path: "refunds/:id", element: <RefundDetailPage /> },
      { path: "documents", element: <DocumentsPage /> },
      { path: "policies", element: <PoliciesPage /> },
      { path: "knowledge", element: <KnowledgePage /> },
      { path: "embeddings", element: <EmbeddingsPage /> },
      { path: "retrieval", element: <RetrievalPage /> },
      { path: "eligibility", element: <EligibilityPage /> },
      { path: "*", element: <NotFoundPage /> },
    ],
  },
]);
