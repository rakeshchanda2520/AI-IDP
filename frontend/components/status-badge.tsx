import type { DocumentStatus } from "@/lib/types";

const styles: Record<DocumentStatus, string> = {
  uploaded: "bg-slate-100 text-slate-700",
  queued: "bg-blue-50 text-blue-700",
  processing: "bg-blue-50 text-blue-700",
  ocr_completed: "bg-cyan-50 text-cyan-700",
  classified: "bg-cyan-50 text-cyan-700",
  extracted: "bg-indigo-50 text-indigo-700",
  validated: "bg-emerald-50 text-emerald-700",
  review_required: "bg-amber-50 text-amber-700",
  approved: "bg-green-50 text-green-700",
  rejected: "bg-rose-50 text-rose-700",
  failed: "bg-red-50 text-red-700"
};

export function StatusBadge({ status }: { status: DocumentStatus }) {
  return (
    <span className={`inline-flex rounded px-2 py-1 text-xs font-medium ${styles[status]}`}>
      {status.replaceAll("_", " ")}
    </span>
  );
}

