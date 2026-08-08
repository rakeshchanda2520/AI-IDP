"use client";

import { ChangeEvent, useEffect, useState } from "react";
import Link from "next/link";
import { FileUp, Loader2, RefreshCcw } from "lucide-react";
import { AppShell } from "@/components/shell";
import { PageHeader } from "@/components/page-header";
import { StatusBadge } from "@/components/status-badge";
import { api } from "@/lib/api";
import type { DocumentSummary } from "@/lib/types";
import { useRequireAuth } from "@/hooks/use-require-auth";

export default function DocumentsPage() {
  const ready = useRequireAuth();
  const [documents, setDocuments] = useState<DocumentSummary[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function loadDocuments() {
    setLoading(true);
    setError(null);
    try {
      setDocuments(await api.documents());
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unable to load documents");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    if (ready) {
      void loadDocuments();
    }
  }, [ready]);

  async function upload(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    if (!file) {
      return;
    }
    setLoading(true);
    setError(null);
    try {
      await api.uploadDocument(file);
      await loadDocuments();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Upload failed");
    } finally {
      setLoading(false);
      event.target.value = "";
    }
  }

  return (
    <AppShell>
      <PageHeader title="Documents" description="Upload, process, and inspect documents moving through the IDP pipeline." />
      <div className="mb-5 flex flex-col gap-3 rounded border border-line bg-white p-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h2 className="text-sm font-semibold">Upload document</h2>
          <p className="mt-1 text-sm text-slate-500">PDF, image, and text files are accepted in the POC.</p>
        </div>
        <label className="focus-ring inline-flex cursor-pointer items-center justify-center gap-2 rounded bg-brand px-4 py-2 text-sm font-medium text-white">
          <FileUp size={18} aria-hidden />
          Select file
          <input className="sr-only" onChange={upload} type="file" />
        </label>
      </div>

      {error ? <p className="mb-4 rounded border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">{error}</p> : null}

      <section className="rounded border border-line bg-white">
        <div className="flex items-center justify-between border-b border-line px-4 py-3">
          <h2 className="text-sm font-semibold">Document queue</h2>
          <button
            className="focus-ring inline-flex items-center gap-2 rounded border border-line px-3 py-2 text-sm hover:bg-slate-50"
            onClick={() => void loadDocuments()}
            type="button"
          >
            {loading ? <Loader2 className="animate-spin" size={16} aria-hidden /> : <RefreshCcw size={16} aria-hidden />}
            Refresh
          </button>
        </div>
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-line text-sm">
            <thead className="bg-panel text-left text-xs uppercase text-slate-500">
              <tr>
                <th className="px-4 py-3 font-medium">File</th>
                <th className="px-4 py-3 font-medium">Type</th>
                <th className="px-4 py-3 font-medium">Status</th>
                <th className="px-4 py-3 font-medium">Pages</th>
                <th className="px-4 py-3 font-medium">Updated</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-line">
              {documents.length === 0 ? (
                <tr>
                  <td className="px-4 py-6 text-slate-500" colSpan={5}>
                    No documents uploaded yet.
                  </td>
                </tr>
              ) : (
                documents.map((document) => (
                  <tr className="hover:bg-slate-50" key={document.id}>
                    <td className="px-4 py-3">
                      <Link className="font-medium text-accent hover:underline" href={`/documents/${document.id}`}>
                        {document.original_filename}
                      </Link>
                    </td>
                    <td className="px-4 py-3 capitalize">{document.document_type ?? "Pending"}</td>
                    <td className="px-4 py-3">
                      <StatusBadge status={document.status} />
                    </td>
                    <td className="px-4 py-3">{document.page_count}</td>
                    <td className="px-4 py-3 text-slate-500">{new Date(document.updated_at).toLocaleString()}</td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </section>
    </AppShell>
  );
}

