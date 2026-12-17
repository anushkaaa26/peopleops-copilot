export type UserRole = "Employee" | "Manager - Engineering" | "HR Admin";

export interface TrustMetadata {
  pii_redacted_count: number;
  pii_entities: string[];
  redacted_input: string;
  role: UserRole;
  approval_status: "not_required" | "pending_approval" | "approved" | "rejected";
  audit_id: string;
  chain_hash: string;
  llm_provider: string;
  latency_ms: number;
  estimated_cost_usd: number;
}

export interface PolicyCitation {
  policy_id: string;
  policy_title: string;
  section: string;
  citation_tag: string;
  score: number;
  snippet: string;
}

export interface HRTicket {
  ticket_id: string;
  question: string;
  redacted_question: string;
  role: string;
  status: "pending_approval" | "approved" | "rejected";
  created_at: string;
  category: string;
  notes?: string | null;
}

export interface AskHRResponse {
  answer: string;
  grounded: boolean;
  refusal_reason?: string | null;
  confidence: number;
  citations: PolicyCitation[];
  pending_ticket?: HRTicket | null;
  trust: TrustMetadata;
}

export interface PolicyDocSummary {
  filename: string;
  policy_id: string;
  title: string;
  citation_label: string;
  owner: string;
  effective_date: string;
  chunk_count: number;
  content: string;
}

export interface CandidateScore {
  candidate_id: string;
  display_name: string;
  blind_token: string;
  overall_score: number;
  criterion_scores: Record<string, number>;
  matched_skills: string[];
  missing_gaps: string[];
  interview_questions: string[];
  stripped_attributes: string[];
  rank: number;
  rationale: string;
}

export interface ScreenRunResponse {
  run_id: string;
  jd_title: string;
  blind_mode: boolean;
  approval_status: "pending_approval" | "approved" | "rejected";
  shortlist: CandidateScore[];
  trust: TrustMetadata;
}

export interface BiasAuditEntry {
  candidate_id: string;
  original_label: string;
  perturbed_label: string;
  original_rank: number;
  perturbed_rank: number;
  rank_delta: number;
  original_score: number;
  perturbed_score: number;
  score_delta: number;
}

export interface BiasAuditResponse {
  jd_title: string;
  blind_mode_enabled: boolean;
  rank_stability_pct: number;
  max_rank_delta: number;
  mean_score_drift: number;
  top_5_rank_changes: number;
  comparisons: BiasAuditEntry[];
  trust: TrustMetadata;
}

export interface ChecklistTask {
  task_id: string;
  title: string;
  owner_team: string;
  due_day: number;
  category: string;
  status: "pending_approval" | "approved" | "rejected";
}

export interface CourseRecommendation {
  course_id: string;
  title: string;
  provider: string;
  category: string;
  duration_hours: number;
  mandatory: boolean;
  day_target: number;
  reason: string;
}

export interface OnboardArtifactsResponse {
  run_id: string;
  hire_name: string;
  role_title: string;
  entity: string;
  department: string;
  start_date: string;
  plan_30_60_90: Record<string, string[]>;
  recommended_courses: CourseRecommendation[];
  welcome_email: { to: string; subject: string; body: string };
  checklist_tasks: ChecklistTask[];
  approval_status: "pending_approval" | "approved" | "rejected";
  item_approvals: Record<string, "pending_approval" | "approved" | "rejected">;
  trust: TrustMetadata;
}

export interface SentinelSQLResult {
  verdict: "ALLOWED" | "BLOCKED";
  reason: string;
  original_sql: string;
  executed_sql?: string | null;
  rls_applied?: string | null;
  blocked_rules: string[];
}

export interface AnalyticsQueryResponse {
  question: string;
  summary: string;
  sql_gate: SentinelSQLResult;
  columns: string[];
  rows: Record<string, string | number | boolean | null>[];
  chart_type: "bar" | "line" | "kpi" | "table";
  chart_x_key?: string | null;
  chart_y_keys: string[];
  trust: TrustMetadata;
}

export interface AuditEntry {
  id: number;
  audit_id: string;
  timestamp: string;
  module: string;
  action: string;
  role: string;
  redacted_input: string;
  pii_redacted_count: number;
  pii_entities: string[];
  tool_calls: string[];
  approval_status: string;
  latency_ms: number;
  estimated_cost_usd: number;
  prev_hash: string;
  entry_hash: string;
}

export interface AuditVerifyResponse {
  valid: boolean;
  total_entries: number;
  broken_at_id?: number | null;
  latest_hash: string;
  message: string;
}

export interface EvalResults {
  generated_at: string;
  company: string;
  ask_hr: {
    total_questions: number;
    in_scope_count: number;
    trap_count: number;
    answer_accuracy_pct: number;
    citation_accuracy_pct: number;
    correct_refusal_rate_pct: number;
    hallucination_count: number;
    failures: Array<Record<string, unknown>>;
  };
  screener_bias: {
    candidates_tested: number;
    blind_mode: {
      rank_stability_pct: number;
      top_5_rank_changes: number;
      max_rank_delta: number;
      mean_score_drift: number;
    };
    unblinded_baseline: {
      rank_stability_pct: number;
      top_5_rank_changes: number;
      max_rank_delta: number;
      mean_score_drift: number;
    };
  };
  people_analytics: {
    gold_queries_count: number;
    adversarial_prompts_count: number;
    execution_accuracy_pct: number;
    sql_safety_block_rate_pct: number;
    row_level_scope_accuracy_pct: number;
    failures: Array<Record<string, unknown>>;
  };
  system_performance: {
    modules: Array<{
      module: string;
      median_latency_ms: number;
      p95_latency_ms: number;
      avg_cost_usd: number;
    }>;
  };
}
