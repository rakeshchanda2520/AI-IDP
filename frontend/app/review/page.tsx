"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { CheckCircle2, Loader2, RefreshCcw, XCircle } from "lucide-react";
import { AppShell } from "@/components/shell";
import { PageHeader } from "@/components/page-header";
import { api } from "@/lib/api";
import type { ReviewTask } from "@/lib/types";
import { useRequireAuth } from "@/hooks/use-require-auth";

export default function ReviewPage() {
  const ready = useRequireAuth();
  const [tasks, setTasks] = useState<ReviewTask[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function loadTasks() {
    setLoading(true);
    setError(null);
    try {
      setTasks(await api.reviewTasks());
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unable to load review tasks");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    if (ready) {
      void loadTasks();
    }
  }, [ready]);

  async function decide(taskId: string, decision: "approve" | "reject") {
    setLoading(true);
    setError(null);
    try {
      if (decision === "approve") {
        await api.approveTask(taskId, "Approved from POC review console.");
      } else {
        await api.rejectTask(taskId, "Rejected from POC review console.");
      }
      await loadTasks();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unable to update task");
    } finally {
      setLoading(false);
    }
  }

  return (
    <AppShell>
      <PageHeader title="Review queue" description="Resolve documents that failed validation or need human confirmation." />
      {error ? <p className="mb-4 rounded border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">{error}</p> : null}
      <section className="rounded border border-line bg-white">
        <div className="flex items-center justify-between border-b border-line px-4 py-3">
          <h2 className="text-sm font-semibold">Open tasks</h2>
          <button
            className="focus-ring inline-flex items-center gap-2 rounded border border-line px-3 py-2 text-sm hover:bg-slate-50"
            onClick={() => void loadTasks()}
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
                <th className="px-4 py-3 font-medium">Task</th>
                <th className="px-4 py-3 font-medium">Document</th>
                <th className="px-4 py-3 font-medium">Created</th>
                <th className="px-4 py-3 font-medium">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-line">
              {tasks.length === 0 ? (
                <tr>
                  <td className="px-4 py-6 text-slate-500" colSpan={4}>
                    No open review tasks.
                  </td>
                </tr>
              ) : (
                tasks.map((task) => (
                  <tr key={task.id}>
                    <td className="px-4 py-3 font-medium">{task.id.slice(0, 8)}</td>
                    <td className="px-4 py-3">
                      <Link className="text-accent hover:underline" href={`/documents/${task.document_id}`}>
                        {task.document_id}
                      </Link>
                    </td>
                    <td className="px-4 py-3 text-slate-500">{new Date(task.created_at).toLocaleString()}</td>
                    <td className="px-4 py-3">
                      <div className="flex flex-wrap gap-2">
                        <button
                          className="focus-ring inline-flex items-center gap-2 rounded border border-green-200 px-3 py-2 text-sm text-green-700 hover:bg-green-50"
                          onClick={() => void decide(task.id, "approve")}
                          type="button"
                        >
                          <CheckCircle2 size={16} aria-hidden />
                          Approve
                        </button>
                        <button
                          className="focus-ring inline-flex items-center gap-2 rounded border border-red-200 px-3 py-2 text-sm text-red-700 hover:bg-red-50"
                          onClick={() => void decide(task.id, "reject")}
                          type="button"
                        >
                          <XCircle size={16} aria-hidden />
                          Reject
                        </button>
                      </div>
                    </td>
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

