export type UserRole = "voter" | "admin" | "auditor";

export interface LoginResponse {
  access_token: string;
  token_type: "bearer";
  expires_in: number;
}

export interface HealthResponse {
  status: string;
  service: string;
  version: string;
  timestamp: string;
}

export interface CurrentUser {
  id: string;
  email: string;
  full_name: string;
  role: UserRole;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export type ElectionStatus = "draft" | "active" | "closed";

export interface Candidate {
  id: string;
  election_id: string;
  name: string;
  description: string;
  symbol: string | null;
  created_at: string;
  updated_at: string;
}

export interface Election {
  id: string;
  title: string;
  description: string;
  status: ElectionStatus;
  start_time: string | null;
  end_time: string | null;
  created_by: string;
  created_at: string;
  updated_at: string;
}

export interface ElectionDetail extends Election {
  candidates: Candidate[];
}

export interface VoterElectionCard {
  election_id: string;
  title: string;
  description: string;
  start_time: string | null;
  end_time: string | null;
  has_voted: boolean;
}

export interface VoteSubmitResponse {
  vote_id: string;
  election_id: string;
  selected_option_id: string;
  chain_index: number;
  submitted_at: string;
  transaction_receipt_hash: string;
  ledger_status: string;
}

export interface ReceiptVerifyResponse {
  election_id: string;
  transaction_receipt_hash: string;
  exists_in_ledger: boolean;
  chain_index: number | null;
  submitted_at: string | null;
  message: string;
}

export interface AuditorOverview {
  elections: number;
  active_elections: number;
  total_votes: number;
  integrity_panel_status: string;
}

export interface ChainVerificationResponse {
  election_id: string;
  total_nodes_checked: number;
  integrity_status: "valid" | "invalid";
  first_corrupted_index: number | null;
  corrupted_indices: number[];
  message: string;
  last_verified_at: string;
}

export interface CandidateTallyItem {
  candidate_id: string;
  candidate_name: string;
  votes: number;
  percentage: number;
}

export interface IntegritySummary {
  status: "valid" | "invalid";
  total_nodes_checked: number;
  first_corrupted_index: number | null;
  corrupted_indices: number[];
  last_verified_at: string;
}

export interface ElectionResultResponse {
  election_id: string;
  election_title: string;
  election_status: ElectionStatus;
  total_votes_cast: number;
  turnout_count: number;
  turnout_percentage: number;
  candidate_tally: CandidateTallyItem[];
  leading_candidate_id: string | null;
  leading_candidate_name: string | null;
  leading_vote_count: number;
  is_tie: boolean;
  integrity_summary: IntegritySummary;
  last_updated: string;
}

export interface VoteTrendPoint {
  bucket: string;
  votes: number;
}

export interface ElectionAnalyticsResponse {
  election_id: string;
  election_title: string;
  total_registered_voters: number;
  total_eligible_voters: number;
  total_votes_cast: number;
  non_voted_count: number;
  turnout_percentage: number;
  election_progress_status: string;
  participation_trend: VoteTrendPoint[];
  generated_at: string;
}

export interface AuditReportPreview {
  report_hash: string;
  generated_at: string;
  election_id: string;
  election_title: string;
  election_status: ElectionStatus;
  total_votes_cast: number;
  turnout_percentage: number;
  integrity_summary: IntegritySummary;
  candidate_tally: CandidateTallyItem[];
  ledger_entries_count: number;
  notes: string;
}

export interface LedgerEntrySafe {
  chain_index: number;
  submitted_at: string;
  previous_hash: string;
  current_hash: string;
  transaction_hash: string;
  anonymized_voter_ref: string;
  is_chain_valid: boolean;
}

export interface LedgerPageResponse {
  election_id: string;
  total_entries: number;
  page: number;
  page_size: number;
  entries: LedgerEntrySafe[];
}

export interface ParticipationRow {
  election_id: string;
  election_title: string;
  status: ElectionStatus;
  total_votes: number;
  distinct_voters: number;
  options_count: number;
}
