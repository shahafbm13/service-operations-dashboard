import { Severity, Status, PriorityTier } from '../types';
import './Badge.css';

const severityColors: Record<Severity, string> = {
  low: 'badge-gray',
  medium: 'badge-blue',
  high: 'badge-orange',
  critical: 'badge-red',
};

const statusColors: Record<Status, string> = {
  open: 'badge-red',
  in_progress: 'badge-blue',
  resolved: 'badge-green',
  ignored: 'badge-gray',
};

const tierColors: Record<PriorityTier, string> = {
  low: 'badge-gray',
  medium: 'badge-blue',
  high: 'badge-orange',
  critical: 'badge-red',
};

function formatLabel(value: string): string {
  return value.replace(/_/g, ' ');
}

export function SeverityBadge({ severity }: { severity: Severity }) {
  return <span className={`badge ${severityColors[severity]}`}>{severity}</span>;
}

export function StatusBadge({ status }: { status: Status }) {
  return <span className={`badge ${statusColors[status]}`}>{formatLabel(status)}</span>;
}

export function TierBadge({ tier }: { tier: PriorityTier }) {
  return <span className={`badge ${tierColors[tier]}`}>{tier}</span>;
}

export function TagBadge({ label, variant = 'default' }: { label: string; variant?: 'default' | 'accent' }) {
  return <span className={`badge tag ${variant === 'accent' ? 'tag-accent' : ''}`}>{label}</span>;
}
