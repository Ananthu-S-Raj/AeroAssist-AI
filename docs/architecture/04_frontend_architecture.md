# Frontend Architecture

## Directory Layout

```
frontend-react/src/
├── main.tsx                      # React entry point
├── App.tsx                       # Root component
├── index.css                     # Tailwind CSS v4 entry
├── app/
│   ├── router.tsx                # React Router config (createBrowserRouter)
│   └── providers.tsx             # QueryClient, ThemeProvider, ErrorBoundary, Toaster
├── api/
│   ├── client.ts                 # Axios instance with interceptors
│   ├── refunds.ts                # Refund API functions
│   ├── documents.ts              # Document API functions
│   ├── policies.ts               # Policy API functions
│   ├── knowledge.ts              # Knowledge/chunk API functions
│   ├── eligibility.ts            # Eligibility API functions
│   ├── retrieval.ts              # Retrieval/search API functions
│   ├── embeddings.ts             # Embedding API functions
│   └── health.ts                 # Health check API
├── types/
│   └── api.ts                    # ApiResponse<T>, PaginatedData<T>, PaginationParams
├── lib/
│   ├── env.ts                    # VITE_API_BASE_URL from import.meta.env
│   └── utils.ts                  # Shared utilities
├── components/
│   ├── layout/
│   │   ├── AppLayout.tsx         # Sidebar + Navbar + Outlet
│   │   ├── Sidebar.tsx           # Collapsible navigation sidebar
│   │   ├── Navbar.tsx            # Top navigation bar
│   │   ├── ThemeProvider.tsx     # Theme context (light/dark/system)
│   │   └── theme-context.ts      # Theme type + useTheme hook
│   ├── shared/
│   │   ├── ErrorBoundary.tsx     # React error boundary
│   │   ├── LoadingPage.tsx       # Full-page loading state
│   │   └── NotFoundPage.tsx      # 404 page
│   └── ui/
│       ├── button.tsx            # shadcn-style button
│       ├── card.tsx              # Card component
│       ├── table.tsx             # Table component
│       ├── badge.tsx             # Badge component
│       ├── skeleton.tsx          # Skeleton loading placeholder
│       ├── StatusBadge.tsx       # Refund status badges
│       ├── StatCard.tsx          # Dashboard stat card
│       ├── PageHeader.tsx        # Page header with title + actions
│       ├── SectionCard.tsx       # Section container card
│       ├── DataTable.tsx         # Data table with sorting
│       ├── EmptyState.tsx        # Empty state placeholder
│       ├── ErrorState.tsx        # Error state display
│       └── LoadingState.tsx      # Loading state spinner/skeleton
├── features/
│   ├── refunds/pages/
│   │   ├── DashboardPage.tsx     # Dashboard overview
│   │   ├── RefundsListPage.tsx   # Refund requests list
│   │   ├── RefundDetailPage.tsx  # Single refund detail
│   │   └── HomePage.tsx          # Landing/home page
│   ├── documents/pages/
│   │   └── DocumentsPage.tsx     # Document management
│   ├── policies/pages/
│   │   └── PoliciesPage.tsx      # Policy document CRUD
│   ├── knowledge/pages/
│   │   └── KnowledgePage.tsx     # Knowledge base / chunks
│   ├── embeddings/pages/
│   │   └── EmbeddingsPage.tsx    # Embedding pipeline status
│   ├── eligibility/pages/
│   │   └── EligibilityPage.tsx   # AI eligibility assessment UI
│   └── retrieval/pages/
│       └── RetrievalPage.tsx     # Policy search/retrieval demo
└── assets/                       # Static assets (images, icons)
```

---

## Component Tree

```mermaid
graph TB
  ROOT["<App/>"]
  ROOT --> PROVIDERS["<Providers/><br/>ErrorBoundary<br/>QueryClientProvider<br/>ThemeProvider<br/>Toaster"]
  PROVIDERS --> ROUTER["<RouterProvider/>"]
  ROUTER --> LAYOUT["<AppLayout/>"]
  LAYOUT --> SIDEBAR["<Sidebar/><br/>collapsible nav links"]
  LAYOUT --> NAVBAR["<Navbar/><br/>theme toggle, user menu"]
  LAYOUT --> OUTLET["<Outlet/>"]

  subgraph "Pages"
    DASH["<DashboardPage/>"]
    HOME["<HomePage/>"]
    LIST["<RefundsListPage/>"]
    DETAIL["<RefundDetailPage/>"]
    DOCS["<DocumentsPage/>"]
    POL["<PoliciesPage/>"]
    KNOW["<KnowledgePage/>"]
    EMBED["<EmbeddingsPage/>"]
    ELIG["<EligibilityPage/>"]
    RET["<RetrievalPage/>"]
    NF["<NotFoundPage/>"]
  end

  OUTLET --> DASH
  OUTLET --> HOME
  OUTLET --> LIST
  OUTLET --> DETAIL
  OUTLET --> DOCS
  OUTLET --> POL
  OUTLET --> KNOW
  OUTLET --> EMBED
  OUTLET --> ELIG
  OUTLET --> RET
  OUTLET --> NF
```

---

## Routing Structure

```mermaid
flowchart LR
  ROOT["/"]
  ROOT --> REDIRECT["→ /dashboard (Navigate replace)"]
  ROOT --> DASH["/dashboard → DashboardPage"]
  ROOT --> HOME["/home → HomePage"]
  ROOT --> REFUNDS["/refunds → RefundsListPage"]
  ROOT --> REFUND_ID["/refunds/:id → RefundDetailPage"]
  ROOT --> DOCS["/documents → DocumentsPage"]
  ROOT --> POL["/policies → PoliciesPage"]
  ROOT --> KNOW["/knowledge → KnowledgePage"]
  ROOT --> EMBED["/embeddings → EmbeddingsPage"]
  ROOT --> RET["/retrieval → RetrievalPage"]
  ROOT --> ELIG["/eligibility → EligibilityPage"]
  ROOT --> CATCH["/* → NotFoundPage"]
```

Router uses `createBrowserRouter` from React Router v7 with a single layout route wrapping all child pages via `<Outlet />`.

---

## API Client Pattern

```mermaid
flowchart LR
  COMP["React Component/Page"]
  COMP --> HOOK["TanStack Query Hook<br/>useQuery / useMutation"]
  HOOK --> API["API Module<br/>(e.g. refundsApi)"]
  API --> CLIENT["Axios Client<br/>(apiClient)"]
  CLIENT --> REQ_INTER["Request Interceptor<br/>X-Request-ID"]
  CLIENT --> RES_INTER["Response Interceptor<br/>Error normalization"]
  RES_INTER --> BACKEND["FastAPI Backend"]
```

### Axios Client (`api/client.ts`)

```typescript
const apiClient = axios.create({
  baseURL: env.API_BASE_URL,         // VITE_API_BASE_URL or "/api/v1"
  headers: { "Content-Type": "application/json" },
});

// Request interceptor — adds unique request ID
apiClient.interceptors.request.use((config) => {
  config.headers["X-Request-ID"] = crypto.randomUUID();
  return config;
});

// Response interceptor — extracts message from error response
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    const message = error.response?.data?.message || error.message || "Error";
    return Promise.reject(new Error(message));
  }
);
```

### API Module Pattern (Example: `api/refunds.ts`)

```typescript
export const refundsApi = {
  list: async () => {
    const { data } = await apiClient.get<ApiResponse<PaginatedData<RefundResponse>>>("/refunds");
    return data.data;
  },
  getById: async (id: number) => {
    const { data } = await apiClient.get<ApiResponse<RefundResponse>>(`/refunds/${id}`);
    return data.data;
  },
  create: async (payload: RefundCreateRequest) => { ... },
  update: async (id: number, payload: RefundUpdateRequest) => { ... },
  validate: async (id: number, payload?: RefundValidationRequest) => { ... },
};
```

---

## State Management (TanStack Query)

```mermaid
flowchart TD
  subgraph "Server State"
    QCLIENT["QueryClient<br/>staleTime: 5min<br/>retry: 1<br/>refetchOnWindowFocus: false"]
    QCLIENT --> QUERIES["useQuery()<br/>auto-caching, background refetch"]
    QCLIENT --> MUTATIONS["useMutation()<br/>optimistic updates, invalidation"]
    QUERIES --> REFRESH["Automatic refetch on stale"]
    MUTATIONS --> INVALIDATE["queryClient.invalidateQueries()"]
  end

  subgraph "Theme State"
    THEME["ThemeProvider + Context<br/>light | dark | system<br/>persisted to localStorage"]
  end

  subgraph "UI State"
    UI["React useState<br/>sidebar collapsed<br/>local form state"]
  end
```

### QueryClient Configuration

```typescript
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 5 * 60 * 1000,   // 5 minutes before refetch
      retry: 1,                     // single retry on failure
      refetchOnWindowFocus: false,  // no automatic refetch on tab switch
    },
  },
});
```

---

## Theme System

```mermaid
flowchart LR
  BOOT["Application Start"]
  BOOT --> CHECK["localStorage.getItem('aeroassist-theme')"]
  CHECK --> STORED{"Found?"}
  STORED -- Yes --> USE_STORED["Use stored value"]
  STORED -- No --> SYSTEM["Detect system preference<br/>window.matchMedia('prefers-color-scheme: dark')"]
  USE_STORED --> APPLY["Apply to document.documentElement<br/>classList.add('light'|'dark')"]
  SYSTEM --> APPLY
  APPLY --> CONTEXT["ThemeContext.Provider<br/>theme, setTheme"]
  CONTEXT --> TOGGLE["User toggle → setTheme()<br/>→ updates state<br/>→ writes to localStorage<br/>→ updates DOM class"]
```

### Theme Types

```typescript
type Theme = "light" | "dark" | "system";
```

The theme system:
- Defaults to `"system"` which resolves via `prefers-color-scheme`
- Persists choice in `localStorage` under key `aeroassist-theme`
- Uses React Context (`ThemeContext`) for global access
- Applies class `"light"` or `"dark"` to `<html>` element for Tailwind CSS

---

## Feature Organization

Each feature module is organized by domain:

```mermaid
flowchart TD
  subgraph "src/features/refunds"
    PAGES["pages/"]
    PAGES --> DASH["DashboardPage.tsx"]
    PAGES --> HOME["HomePage.tsx"]
    PAGES --> LIST["RefundsListPage.tsx"]
    PAGES --> DETAIL["RefundDetailPage.tsx"]
  end

  subgraph "src/features/documents"
    DPAGES["pages/"]
    DPAGES --> DOC["DocumentsPage.tsx"]
  end

  subgraph "src/features/policies"
    PPAGES["pages/"]
    PPAGES --> POL["PoliciesPage.tsx"]
  end

  subgraph "src/features/knowledge"
    KPAGES["pages/"]
    KPAGES --> KNOW["KnowledgePage.tsx"]
  end

  subgraph "src/features/embeddings"
    EPAGES["pages/"]
    EPAGES --> EMBED["EmbeddingsPage.tsx"]
  end

  subgraph "src/features/eligibility"
    ELPAGES["pages/"]
    ELPAGES --> ELIG["EligibilityPage.tsx"]
  end

  subgraph "src/features/retrieval"
    RPAGES["pages/"]
    RPAGES --> RET["RetrievalPage.tsx"]
  end
```

---

## UI Component Hierarchy

```
<AppLayout>
├── <Sidebar collapsed={bool} onToggle={fn}>
│   ├── Nav links (Dashboard, Refunds, Documents, Policies, etc.)
│   └── Collapse toggle
├── <Navbar>
│   ├── Theme toggle (light/dark/system)
│   └── User menu
└── <main>
    └── <Outlet /> → Page Component
        ├── <PageHeader title={string} />
        ├── <StatCard label={string} value={number} />
        ├── <DataTable columns={[]} data={[]} />
        │   └── <StatusBadge status={string} />
        ├── <SectionCard title={string}>
        │   └── Content
        ├── <LoadingState /> | <EmptyState /> | <ErrorState />
        └── <NotFoundPage />
```

### Third-Party UI Dependencies

| Package | Purpose |
|---|---|
| `@base-ui/react` | Accessible UI primitives |
| `@tanstack/react-query` | Server state management, caching |
| `@tanstack/react-query-devtools` | Dev tools for query debugging |
| `axios` | HTTP client with interceptors |
| `class-variance-authority` | Component variant management |
| `lucide-react` | Icon set |
| `react-hook-form` | Form state management |
| `react-router-dom` | Client-side routing |
| `shadcn` | Component library (style primitives) |
| `sonner` | Toast notifications |
| `tailwind-merge` | Tailwind class merging |
| `zod` | Schema validation |
| `tailwindcss` v4 | Utility-first CSS framework |
