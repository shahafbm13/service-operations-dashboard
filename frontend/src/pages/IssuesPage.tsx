import { useMemo, useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Link, useSearchParams } from 'react-router-dom';
import { api } from '../api/client';
import { SeverityBadge, StatusBadge, TagBadge } from '../components/Badge';
import { EmptyState, ErrorState, LoadingState } from '../components/StateMessage';
import { Category, Environment, Severity, SortField, SortOrder, Status } from '../types';
import './IssuesPage.css';

const STATUSES: Status[] = ['open', 'in_progress', 'resolved', 'ignored'];
const SEVERITIES: Severity[] = ['low', 'medium', 'high', 'critical'];
const ENVIRONMENTS: Environment[] = ['development', 'staging', 'production'];
const CATEGORIES: Category[] = ['bug', 'performance', 'reliability', 'deployment', 'data', 'security'];

export function IssuesPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const [status, setStatus] = useState<Status | ''>((searchParams.get('status') as Status) || '');
  const [severity, setSeverity] = useState<Severity | ''>((searchParams.get('severity') as Severity) || '');
  const [environment, setEnvironment] = useState<Environment | ''>(
    (searchParams.get('environment') as Environment) || ''
  );
  const [category, setCategory] = useState<Category | ''>((searchParams.get('category') as Category) || '');
  const [sortBy, setSortBy] = useState<SortField>(
    (searchParams.get('sort_by') as SortField) || 'created_at'
  );
  const [sortOrder, setSortOrder] = useState<SortOrder>(
    (searchParams.get('sort_order') as SortOrder) || 'desc'
  );

  const queryParams = useMemo(() => {
    const params: Record<string, string> = { sort_by: sortBy, sort_order: sortOrder };
    if (status) params.status = status;
    if (severity) params.severity = severity;
    if (environment) params.environment = environment;
    if (category) params.category = category;
    return params;
  }, [status, severity, environment, category, sortBy, sortOrder]);

  const issuesQuery = useQuery({
    queryKey: ['issues', queryParams],
    queryFn: () => api.getIssues(queryParams),
  });

  const applyFilters = () => {
    const params: Record<string, string> = { sort_by: sortBy, sort_order: sortOrder };
    if (status) params.status = status;
    if (severity) params.severity = severity;
    if (environment) params.environment = environment;
    if (category) params.category = category;
    setSearchParams(params);
  };

  const clearFilters = () => {
    setStatus('');
    setSeverity('');
    setEnvironment('');
    setCategory('');
    setSortBy('created_at');
    setSortOrder('desc');
    setSearchParams({});
  };

  if (issuesQuery.isLoading) return <LoadingState title="Loading issues..." />;
  if (issuesQuery.isError) {
    return <ErrorState title="Failed to load issues" message="Check that the API is running." />;
  }

  const issues = issuesQuery.data!;

  return (
    <div className="issues-page">
      <div className="page-header">
        <h2>Issues</h2>
        <p>{issues.length} issue{issues.length !== 1 ? 's' : ''} found</p>
      </div>

      <div className="filters-bar">
        <select value={status} onChange={(e) => setStatus(e.target.value as Status | '')}>
          <option value="">All statuses</option>
          {STATUSES.map((s) => (
            <option key={s} value={s}>{s.replace(/_/g, ' ')}</option>
          ))}
        </select>

        <select value={severity} onChange={(e) => setSeverity(e.target.value as Severity | '')}>
          <option value="">All severities</option>
          {SEVERITIES.map((s) => (
            <option key={s} value={s}>{s}</option>
          ))}
        </select>

        <select value={environment} onChange={(e) => setEnvironment(e.target.value as Environment | '')}>
          <option value="">All environments</option>
          {ENVIRONMENTS.map((e) => (
            <option key={e} value={e}>{e}</option>
          ))}
        </select>

        <select value={category} onChange={(e) => setCategory(e.target.value as Category | '')}>
          <option value="">All categories</option>
          {CATEGORIES.map((c) => (
            <option key={c} value={c}>{c}</option>
          ))}
        </select>

        <select value={sortBy} onChange={(e) => setSortBy(e.target.value as SortField)}>
          <option value="created_at">Newest first</option>
          <option value="priority_score">Priority score</option>
          <option value="severity">Severity</option>
          <option value="affected_users">Affected users</option>
        </select>

        <select value={sortOrder} onChange={(e) => setSortOrder(e.target.value as SortOrder)}>
          <option value="desc">Descending</option>
          <option value="asc">Ascending</option>
        </select>

        <button className="btn btn-primary" onClick={applyFilters}>Apply</button>
        <button className="btn btn-secondary" onClick={clearFilters}>Clear</button>
      </div>

      {issues.length === 0 ? (
        <EmptyState title="No issues match your filters" message="Try adjusting or clearing filters." />
      ) : (
        <div className="table-wrapper">
          <table className="issues-table">
            <thead>
              <tr>
                <th>Title</th>
                <th>Service</th>
                <th>Environment</th>
                <th>Category</th>
                <th>Severity</th>
                <th>Priority</th>
                <th>Status</th>
                <th>Users</th>
                <th>Flags</th>
              </tr>
            </thead>
            <tbody>
              {issues.map((issue) => (
                <tr key={issue.id}>
                  <td>
                    <Link to={`/issues/${issue.id}`} className="issue-link">
                      {issue.title}
                    </Link>
                  </td>
                  <td className="mono">{issue.service_name}</td>
                  <td>{issue.environment}</td>
                  <td>{issue.category}</td>
                  <td><SeverityBadge severity={issue.severity} /></td>
                  <td className="score-cell">{issue.priority_score}</td>
                  <td><StatusBadge status={issue.status} /></td>
                  <td>{issue.affected_users.toLocaleString()}</td>
                  <td className="flags-cell">
                    {issue.is_customer_facing && <TagBadge label="Customer" variant="accent" />}
                    {issue.is_recurring && <TagBadge label="Recurring" />}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
