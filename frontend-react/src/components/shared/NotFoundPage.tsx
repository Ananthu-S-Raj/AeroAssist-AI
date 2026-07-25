import { useRouteError, isRouteErrorResponse, Link } from "react-router-dom";
import { FileQuestion, ArrowLeft } from "lucide-react";

export function NotFoundPage() {
  const error = useRouteError();

  let title = "Page Not Found";
  let message = "The page you are looking for does not exist.";

  if (isRouteErrorResponse(error)) {
    title = `${error.status} ${error.statusText}`;
    message = error.data?.message || message;
  }

  return (
    <div className="flex min-h-[600px] flex-col items-center justify-center gap-4 p-8 text-center">
      <FileQuestion className="h-16 w-16 text-muted-foreground" />
      <h1 className="text-3xl font-bold text-foreground">{title}</h1>
      <p className="max-w-md text-muted-foreground">{message}</p>
      <Link
        to="/"
        className="mt-4 inline-flex items-center gap-2 rounded-md bg-primary px-4 py-2 text-sm font-medium text-primary-foreground hover:bg-primary/90"
      >
        <ArrowLeft className="h-4 w-4" />
        Back to Home
      </Link>
    </div>
  );
}
