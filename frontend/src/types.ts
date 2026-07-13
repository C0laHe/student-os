export type AcademicItemType = "deadline" | "action_item" | "information" | "other";

export interface SourceEmail {
  id: number;
  gmail_message_id: string;
  sender: string;
  subject: string;
  received_at: string;
  snippet: string;
}

export interface SourceEmailDetail extends SourceEmail {
  body_text: string;
}

export interface AcademicItem {
  id: number;
  item_type: AcademicItemType;
  title: string;
  summary: string;
  course: string | null;
  due_at: string | null;
  action_required: string | null;
  confidence: number;
  status: string;
  source_email: SourceEmail;
}

export interface SyncSummary {
  source_emails_processed: number;
  academic_emails_found: number;
  items_created: number;
}

export interface GoogleLoginResponse {
  authorization_url: string | null;
  configured: boolean;
  message: string;
}
