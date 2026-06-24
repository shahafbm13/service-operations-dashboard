export type Environment = 'development' | 'staging' | 'production';
export type Category = 'bug' | 'performance' | 'reliability' | 'deployment' | 'data' | 'security';
export type Severity = 'low' | 'medium' | 'high' | 'critical';
export type Status = 'open' | 'in_progress' | 'resolved' | 'ignored';
export type PriorityTier = 'low' | 'medium' | 'high' | 'critical';
export type SortField = 'created_at' | 'severity' | 'priority_score' | 'affected_users';
export type SortOrder = 'asc' | 'desc';

export interface Issue {
  id: number;
  title: string;
  description: string;
  service_name: string;
  environment: Environment;
  category: Category;
  severity: Severity;
  status: Status;
  affected_users: number;
  is_customer_facing: boolean;
  is_recurring: boolean;
  priority_score: number;
  priority_tier: PriorityTier;
  priority_explanation: string[];
  recommended_action: string;
  created_at: string;
  updated_at: string;
}

export interface IssueSummary {
  total_open: number;
  critical_issues: number;
  production_issues: number;
  customer_facing_issues: number;
  average_priority_score: number;
}

export interface IssueFilters {
  status?: Status;
  severity?: Severity;
  environment?: Environment;
  category?: Category;
  sort_by?: SortField;
  sort_order?: SortOrder;
}
