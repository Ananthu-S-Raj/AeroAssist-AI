import { useState, useRef } from "react";
import { Upload, X } from "lucide-react";
import { Card, CardContent, CardFooter, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";

interface UploadDialogProps {
  open: boolean;
  onClose: () => void;
  onUpload: (data: UploadFormData) => void;
  loading?: boolean;
}

export interface UploadFormData {
  policyCode: string;
  title: string;
  category: string;
  version: string;
  effectiveDate: string;
  uploadedBy: string;
  description: string;
  notes: string;
  file: File | null;
}

const defaultForm: UploadFormData = {
  policyCode: "",
  title: "",
  category: "refund",
  version: "1.0",
  effectiveDate: new Date().toISOString().split("T")[0],
  uploadedBy: "admin",
  description: "",
  notes: "",
  file: null,
};

const categories = [
  { value: "refund", label: "Refund" },
  { value: "baggage", label: "Baggage" },
  { value: "flight_change", label: "Flight Change" },
  { value: "customer_service", label: "Customer Service" },
  { value: "general", label: "General" },
];

export function UploadDialog({ open, onClose, onUpload, loading }: UploadDialogProps) {
  const [form, setForm] = useState<UploadFormData>(defaultForm);
  const [dragOver, setDragOver] = useState(false);
  const fileRef = useRef<HTMLInputElement>(null);

  if (!open) return null;

  const set = (key: keyof UploadFormData, value: string) =>
    setForm((prev) => ({ ...prev, [key]: value }));

  const handleFileDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setDragOver(false);
    const file = e.dataTransfer.files[0];
    if (file?.type === "application/pdf") {
      setForm((prev) => ({ ...prev, file }));
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0] ?? null;
    if (file) setForm((prev) => ({ ...prev, file }));
  };

  const isValid =
    form.policyCode.trim() &&
    form.title.trim() &&
    form.version.trim() &&
    form.effectiveDate &&
    form.uploadedBy.trim() &&
    form.file;

  const handleSubmit = () => {
    if (!isValid || !form.file) return;
    onUpload(form);
  };

  const handleClose = () => {
    setForm(defaultForm);
    onClose();
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 overflow-y-auto py-8">
      <Card className="mx-4 w-full max-w-lg shadow-lg">
        <CardHeader>
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <Upload className="h-5 w-5 text-primary" />
              <CardTitle className="text-lg">Upload Policy</CardTitle>
            </div>
            <button
              onClick={handleClose}
              className="rounded-md p-1 text-muted-foreground hover:bg-accent"
            >
              <X className="h-4 w-4" />
            </button>
          </div>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-1.5">
              <label className="text-sm font-medium">Policy Code *</label>
              <input
                className="flex h-9 w-full rounded-md border border-input bg-background px-3 py-1 text-sm shadow-sm transition-colors focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring"
                placeholder="e.g. FR-203"
                value={form.policyCode}
                onChange={(e) => set("policyCode", e.target.value)}
              />
            </div>
            <div className="space-y-1.5">
              <label className="text-sm font-medium">Version *</label>
              <input
                className="flex h-9 w-full rounded-md border border-input bg-background px-3 py-1 text-sm shadow-sm transition-colors focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring"
                placeholder="e.g. 2.1"
                value={form.version}
                onChange={(e) => set("version", e.target.value)}
              />
            </div>
          </div>

          <div className="space-y-1.5">
            <label className="text-sm font-medium">Title *</label>
            <input
              className="flex h-9 w-full rounded-md border border-input bg-background px-3 py-1 text-sm shadow-sm transition-colors focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring"
              placeholder="Policy title"
              value={form.title}
              onChange={(e) => set("title", e.target.value)}
            />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-1.5">
              <label className="text-sm font-medium">Category *</label>
              <select
                className="flex h-9 w-full rounded-md border border-input bg-background px-3 py-1 text-sm shadow-sm transition-colors focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring"
                value={form.category}
                onChange={(e) => set("category", e.target.value)}
              >
                {categories.map((c) => (
                  <option key={c.value} value={c.value}>
                    {c.label}
                  </option>
                ))}
              </select>
            </div>
            <div className="space-y-1.5">
              <label className="text-sm font-medium">Effective Date *</label>
              <input
                type="date"
                className="flex h-9 w-full rounded-md border border-input bg-background px-3 py-1 text-sm shadow-sm transition-colors focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring"
                value={form.effectiveDate}
                onChange={(e) => set("effectiveDate", e.target.value)}
              />
            </div>
          </div>

          <div className="space-y-1.5">
            <label className="text-sm font-medium">Uploaded By *</label>
            <input
              className="flex h-9 w-full rounded-md border border-input bg-background px-3 py-1 text-sm shadow-sm transition-colors focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring"
              placeholder="Your name"
              value={form.uploadedBy}
              onChange={(e) => set("uploadedBy", e.target.value)}
            />
          </div>

          <div className="space-y-1.5">
            <label className="text-sm font-medium">Description</label>
            <textarea
              className="flex min-h-[60px] w-full rounded-md border border-input bg-background px-3 py-2 text-sm shadow-sm transition-colors focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring"
              placeholder="Optional description"
              value={form.description}
              onChange={(e) => set("description", e.target.value)}
            />
          </div>

          <div className="space-y-1.5">
            <label className="text-sm font-medium">Notes</label>
            <textarea
              className="flex min-h-[60px] w-full rounded-md border border-input bg-background px-3 py-2 text-sm shadow-sm transition-colors focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring"
              placeholder="Optional notes"
              value={form.notes}
              onChange={(e) => set("notes", e.target.value)}
            />
          </div>

          <div
            className={`flex cursor-pointer flex-col items-center justify-center rounded-lg border-2 border-dashed p-6 transition-colors ${
              dragOver
                ? "border-primary bg-primary/5"
                : form.file
                  ? "border-green-500 bg-green-50 dark:bg-green-950/20"
                  : "border-muted-foreground/25 hover:border-muted-foreground/50"
            }`}
            onDragOver={(e) => {
              e.preventDefault();
              setDragOver(true);
            }}
            onDragLeave={() => setDragOver(false)}
            onDrop={handleFileDrop}
            onClick={() => fileRef.current?.click()}
          >
            <input
              ref={fileRef}
              type="file"
              accept="application/pdf"
              className="hidden"
              onChange={handleFileChange}
            />
            {form.file ? (
              <div className="text-center">
                <p className="text-sm font-medium text-green-700 dark:text-green-400">
                  {form.file.name}
                </p>
                <p className="text-xs text-muted-foreground mt-1">
                  {(form.file.size / 1024).toFixed(1)} KB
                </p>
              </div>
            ) : (
              <div className="text-center">
                <Upload className="mx-auto h-8 w-8 text-muted-foreground" />
                <p className="mt-2 text-sm font-medium text-muted-foreground">
                  Drop PDF here or click to browse
                </p>
              </div>
            )}
          </div>
        </CardContent>
        <CardFooter className="flex justify-end gap-3">
          <Button variant="outline" onClick={handleClose} disabled={loading}>
            Cancel
          </Button>
          <Button onClick={handleSubmit} disabled={!isValid || loading}>
            {loading ? "Uploading..." : "Upload Policy"}
          </Button>
        </CardFooter>
      </Card>
    </div>
  );
}
