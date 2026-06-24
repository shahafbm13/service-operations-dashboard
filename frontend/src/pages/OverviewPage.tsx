import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { api } from '../api/client';
import { SeverityBadge, StatusBadge, TierBadge } from '../components/Badge';
import { ErrorState, LoadingState } from '../components/StateMessage';
import './OverviewPage.css';

function SummaryCard({ label, value, accent }: { label: string; value: string | number; accent?: string }) {
  return (
    <div className={`summary-card ${accent || ''}`}>
      <span className="summary-label">{label}</span>
      <span className="summary-value">{value}</span>
    </div>
  );
}

export function OverviewPage() {
  const summaryQuery = useQuery({ queryKey: ['summary'], queryFn: api.getSummary });
  const topQuery = useQuery({ queryKey: ['top-priority'], queryFn: () => api.getTopPriority(5) });

  if (summaryQuery.isLoading || topQuery.isLoading) {
    return <LoadingState title="Loading dashboard..." />;
  }

  if (summaryQuery.isError || topQuery.isError) {
    return (
      <ErrorState
        title="Failed to load dashboard"
        message="Make sure the backend API is running on port 8000."
      />
    );
  }

  const summary = summaryQuery.data!;
  const topIssues = topQuery.data!;

  return (
    <div className="overview">
      <div className="page-header">
        <h2>Overview</h2>
        <p>Operational snapshot of open service issues</p>
      </div>

      <div className="summary-grid">
        <SummaryCard label="Open Issues" value={summary.total_open} />
        <SummaryCard label="Critical" value={summary.critical_issues} accent="accent-red" />
        <SummaryCard label="Production" value={summary.production_issues} accent="accent-orange" />
        <SummaryCard label="Customer-Facing" value={summary.customer_facing_issues} accent="accent-purple" />
        <SummaryCard label="Avg Priority Score" value={summary.average_priority_score} accent="accent-blue" />
      </div>

      <section className="top-priority-section">
        <div className="section-header">
          <h3>Top Priority Issues</h3>
          <Link to="/issues?sort_by=priority_score&sort_order=desc" className="view-all-link">
            View all →
          </Link>
        </div>

        {topIssues.length === 0 ? (
          <p className="no-issues">No open issues requiring attention.</p>
        ) : (
          <div className="top-issues-list">
            {topIssues.map((issue) => (
              <Link to={`/issues/${issue.id}`} key={issue.id} className="top-issue-card">
                <div className="top-issue-header">
                  <span className="top-issue-title">{issue.title}</span>
                  <TierBadge tier={issue.priority_tier} />
                </div>
                <div className="top-issue-meta">
                  <span>{issue.service_name}</span>
                  <span>·</span>
                  <span>{issue.environment}</span>
                  <span>·</span>
                  <SeverityBadge severity={issue.severity} />
                  <span>·</span>
                  <StatusBadge status={issue.status} />
                </div>
                <div className="top-issue-score">Score: {issue.priority_score}</div>
              </Link>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
