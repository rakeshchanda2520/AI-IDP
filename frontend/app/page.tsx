"use client";

import { useEffect, useState } from "react";
import { AlertTriangle, CheckCircle2, FileText, Inbox, Loader2 } from "lucide-react";
import { AppShell } from "@/components/shell";
import { PageHeader } from "@/components/page-header";
import { api } from "@/lib/api";
import type { DashboardSummary } from "@/lib/types";
import { useRequireAuth } from "@/hooks/use-require-auth";

const statConfig = [
  { key: "total_documents", label: "Total documents", icon: FileText, tone: "text-accent" },
  { key: "processed_documents", label: "Processed", icon: CheckCircle2, tone: "text-brand" },
  { key: "pending_reviews", label: "Pending review", icon: Inbox, tone: "text-warn" },
  { key: "failed_documents", label: "Failed", icon: AlertTriangle, tone: "text-red-600" }
] as const;

export default function DashboardPage() {
  const ready = useRequireAuth();
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!ready) {
      return;
    }
    api
      .dashboard()
      .then(setSummary)
      .catch((caught) => setError(caught instanceof Error ? caught.message : "Unable to load dashboard"));
  }, [ready]);

  return (
    <AppShell>
      <PageHeader title="Dashboard" description="Operational view of uploaded documents, review work, and processing outcomes." />
      {!ready || (!summary && !error) ? (
        <div className="flex items-center gap-2 text-sm text-slate-600">
          <Loader2 className="animate-spin" size={16} aria-hidden />
          Loading dashboard
        </div>
      ) : null}
      {error ? <p className="rounded border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">{error}</p> : null}
      {summary ? (
        <div className="space-y-6">
          <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
            {statConfig.map((item) => {
              const Icon = item.icon;
              return (
                <div key={item.key} className="rounded border border-line bg-white p-4 shadow-sm">
                  <div className="flex items-center justify-between">
                    <span className="text-sm text-slate-500">{item.label}</span>
                    <Icon className={item.tone} size={18} aria-hidden />
                  </div>
                  <div className="mt-3 text-3xl font-semibold">{summary[item.key]}</div>
                </div>
              );
            })}
          </section>

          <section className="rounded border border-line bg-white">
            <div className="border-b border-line px-4 py-3">
              <h2 className="text-sm font-semibold">Documents by type</h2>
            </div>
            <div className="divide-y divide-line">
              {Object.entries(summary.documents_by_type).length === 0 ? (
                <p className="px-4 py-6 text-sm text-slate-500">No documents have been processed yet.</p>
              ) : (
                Object.entries(summary.documents_by_type).map(([type, count]) => (
                  <div className="flex items-center justify-between px-4 py-3 text-sm" key={type}>
                    <span className="capitalize">{type}</span>
                    <span className="font-medium">{count}</span>
                  </div>
                ))
              )}
            </div>
          </section>
        </div>
      ) : null}
    </AppShell>
  );
}

