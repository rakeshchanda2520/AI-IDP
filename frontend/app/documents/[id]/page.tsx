"use client";

import { useCallback, useEffect, useState } from "react";
import { FileText, Loader2, Play } from "lucide-react";
import { AppShell } from "@/components/shell";
import { PageHeader } from "@/components/page-header";
import { StatusBadge } from "@/components/status-badge";
import { api } from "@/lib/api";
import type { DocumentDetail } from "@/lib/types";
import { useRequireAuth } from "@/hooks/use-require-auth";

export default function DocumentDetailPage({ params }: { params: { id: string } }) {
  const ready = useRequireAuth();
  const [document, setDocument] = useState<DocumentDetail | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const loadDocument = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      setDocument(await api.document(params.id));
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unable to load document");
    } finally {
      setLoading(false);
    }
  }, [params.id]);

  useEffect(() => {
    if (ready) {
      void loadDocument();
    }
  }, [loadDocument, ready]);

  async function reprocess() {
    setLoading(true);
    try {
      await api.processDocument(params.id);
      await loadDocument();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unable to start processing");
    } finally {
      setLoading(false);
    }
  }

  return (
    <AppShell>
      <PageHeader title="Document detail" description="Review OCR text, classification, and extracted fields for a processed document." />
      {error ? <p className="mb-4 rounded border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">{error}</p> : null}
      {loading && !document ? (
        <div className="flex items-center gap-2 text-sm text-slate-600">
          <Loader2 className="animate-spin" size={16} aria-hidden />
          Loading document
        </div>
      ) : null}
      {document ? (
        <div className="space-y-5">
          <section className="rounded border border-line bg-white p-4">
            <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-start">
              <div className="flex gap-3">
                <div className="flex h-10 w-10 items-center justify-center rounded bg-slate-100 text-slate-700">
                  <FileText size={20} aria-hidden />
                </div>
                <div>
                  <h2 className="font-semibold">{document.original_filename}</h2>
                  <p className="mt-1 text-sm text-slate-500">
                    {document.document_type ?? "Unknown"} · {document.page_count} pages
                  </p>
                </div>
              </div>
              <div className="flex items-center gap-2">
                <StatusBadge status={document.status} />
                <button
                  className="focus-ring inline-flex items-center gap-2 rounded border border-line px-3 py-2 text-sm hover:bg-slate-50"
                  onClick={() => void reprocess()}
                  type="button"
                >
                  <Play size={16} aria-hidden />
                  Process
                </button>
              </div>
            </div>
          </section>

          <section className="grid gap-5 xl:grid-cols-[minmax(0,1fr)_420px]">
            <div className="rounded border border-line bg-white">
              <div className="border-b border-line px-4 py-3">
                <h2 className="text-sm font-semibold">OCR text</h2>
              </div>
              <pre className="max-h-[620px] overflow-auto whitespace-pre-wrap p-4 text-sm leading-6 text-slate-700">
                {document.ocr_text || "No OCR text is available yet."}
              </pre>
            </div>

            <div className="rounded border border-line bg-white">
              <div className="border-b border-line px-4 py-3">
                <h2 className="text-sm font-semibold">Extracted fields</h2>
              </div>
              <div className="divide-y divide-line">
                {document.extracted_fields.length === 0 ? (
                  <p className="px-4 py-6 text-sm text-slate-500">No fields extracted yet.</p>
                ) : (
                  document.extracted_fields.map((field) => (
                    <div className="px-4 py-3 text-sm" key={field.id}>
                      <div className="flex items-center justify-between gap-3">
                        <span className="font-medium">{field.name.replaceAll("_", " ")}</span>
                        <span className="text-xs text-slate-500">
                          {field.confidence ? `${Math.round(field.confidence * 100)}%` : "No confidence"}
                        </span>
                      </div>
                      <p className="mt-1 break-words text-slate-600">
                        {field.value_text ?? JSON.stringify(field.value_json)}
                      </p>
                    </div>
                  ))
                )}
              </div>
            </div>
          </section>
        </div>
      ) : null}
    </AppShell>
  );
}
