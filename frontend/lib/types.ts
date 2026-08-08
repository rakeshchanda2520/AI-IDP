export type DocumentStatus =
  | "uploaded"
  | "queued"
  | "processing"
  | "ocr_completed"
  | "classified"
  | "extracted"
  | "validated"
  | "review_required"
  | "approved"
  | "rejected"
  | "failed";

export type User = {
  id: string;
  email: string;
  full_name: string;
  is_active: boolean;
  roles: string[];
};

export type DocumentSummary = {
  id: string;
  original_filename: string;
  content_type: string;
  status: DocumentStatus;
  document_type: string | null;
  classification_confidence: number | null;
  page_count: number;
  created_at: string;
  updated_at: string;
};

export type ExtractedField = {
  id: string;
  name: string;
  value_text: string | null;
  value_json: unknown;
  confidence: number | null;
  source_page: number | null;
};

export type DocumentDetail = DocumentSummary & {
  ocr_text: string | null;
  extracted_fields: ExtractedField[];
  pages: Array<{
    id: string;
    page_number: number;
    text: string;
    image_path: string | null;
    ocr_confidence: number | null;
  }>;
};

export type ReviewTask = {
  id: string;
  document_id: string;
  status: "open" | "approved" | "rejected";
  assigned_to_id: string | null;
  created_at: string;
  updated_at: string;
};

export type DashboardSummary = {
  total_documents: number;
  processed_documents: number;
  failed_documents: number;
  pending_reviews: number;
  approved_documents: number;
  documents_by_type: Record<string, number>;
};

export type ChatResponse = {
  conversation_id: string;
  message: string;
  citations: Array<{
    document_id: string;
    page_number: number | null;
    snippet: string;
  }>;
};

