import { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Link, useParams } from 'react-router-dom';
import { api } from '../api/client';
import { SeverityBadge, StatusBadge, TagBadge, TierBadge } from '../components/Badge';
import { ErrorState, LoadingState } from '../components/StateMessage';
import { Status } from '../types';
import './IssueDetailPage.css';

const STATUSES: Status[] = ['open', 'in_progress', 'resolved', 'ignored'];

export function IssueDetailPage() {
  const { id } = useParams<{ id: string }>();
  const issueId = Number(id);
  const queryClient = useQueryClient();
  const [selectedStatus, setSelectedStatus] = useState<Status | ''>('');

  const issueQuery = useQuery({
    queryKey: ['issue', issueId],
    queryFn: () => api.getIssue(issueId),
    enabled: !isNaN(issueId),
  });

  const updateMutation = useMutation({
    mutationFn: (status: Status) => api.updateStatus(issueId, status),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['issue', issueId] });
      queryClient.invalidateQueries({ queryKey: ['issues'] });
      queryClient.invalidateQueries({ queryKey: ['summary'] });
      queryClient.invalidateQueries({ queryKey: ['top-priority'] });
    },
  });

  if (issueQuery.isLoading) return <LoadingState title="Loading issue..." />;
  if (issueQuery.isError || !issueQuery.data) {
    return (
      <div>
        <Link to="/issues" className="back-link">← Back to issues</Link>
        <ErrorState title="Issue not found" message="The requested issue does not exist." />
      </div>
    );
  }

  const issue = issueQuery.data;
  const currentStatus = selectedStatus || issue.status;

  return (
    <div className="issue-detail">
      <Link to="/issues" className="back-link">← Back to issues</Link>

      <div className="detail-header">
        <div>
          <h2>{issue.title}</h2>
          <div className="detail-badges">
            <SeverityBadge severity={issue.severity} />
            <StatusBadge status={issue.status} />
            <TierBadge tier={issue.priority_tier} />
            {issue.is_customer_facing && <TagBadge label="Customer-facing" variant="accent" />}
            {issue.is_recurring && <TagBadge label="Recurring" />}
          </div>
        </div>
        <div className="priority-box">
          <span className="priority-score">{issue.priority_score}</span>
          <span className="priority-label">Priority Score</span>
        </div>
      </div>

      <div className="detail-grid">
        <section className="detail-card">
          <h3>Description</h3>
          <p>{issue.description}</p>
        </section>

        <section className="detail-card">
          <h3>Details</h3>
          <dl className="detail-list">
            <div><dt>Service</dt><dd>{issue.service_name}</dd></div>
            <div><dt>Environment</dt><dd>{issue.environment}</dd></div>
            <div><dt>Category</dt><dd>{issue.category}</dd></div>
            <div><dt>Affected Users</dt><dd>{issue.affected_users.toLocaleString()}</dd></div>
            <div><dt>Created</dt><dd>{new Date(issue.created_at).toLocaleString()}</dd></div>
            <div><dt>Updated</dt><dd>{new Date(issue.updated_at).toLocaleString()}</dd></div>
          </dl>
        </section>

        <section className="detail-card">
          <h3>Priority Explanation</h3>
          <ul className="explanation-list">
            {issue.priority_explanation.map((line, i) => (
              <li key={i}>{line}</li>
            ))}
          </ul>
        </section>

        <section className="detail-card action-card">
          <h3>Recommended Action</h3>
          <p className="recommended-action">{issue.recommended_action}</p>

          <div className="status-update">
            <label htmlFor="status-select">Update Status</label>
            <div className="status-controls">
              <select
                id="status-select"
                value={currentStatus}
                onChange={(e) => setSelectedStatus(e.target.value as Status)}
              >
                {STATUSES.map((s) => (
                  <option key={s} value={s}>{s.replace(/_/g, ' ')}</option>
                ))}
              </select>
              <button
                className="btn btn-primary"
                disabled={currentStatus === issue.status || updateMutation.isPending}
                onClick={() => updateMutation.mutate(currentStatus as Status)}
              >
                {updateMutation.isPending ? 'Saving...' : 'Save'}
              </button>
            </div>
            {updateMutation.isError && (
              <p className="update-error">Failed to update status. Please try again.</p>
            )}
            {updateMutation.isSuccess && (
              <p className="update-success">Status updated successfully.</p>
            )}
          </div>
        </section>
      </div>
    </div>
  );
}
