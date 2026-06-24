import './StateMessage.css';

interface StateMessageProps {
  title: string;
  message?: string;
}

export function LoadingState({ title = 'Loading...' }: { title?: string }) {
  return (
    <div className="state-message">
      <div className="spinner" />
      <p>{title}</p>
    </div>
  );
}

export function ErrorState({ title, message }: StateMessageProps) {
  return (
    <div className="state-message error">
      <span className="state-icon">!</span>
      <div>
        <h3>{title}</h3>
        {message && <p>{message}</p>}
      </div>
    </div>
  );
}

export function EmptyState({ title, message }: StateMessageProps) {
  return (
    <div className="state-message empty">
      <span className="state-icon">—</span>
      <div>
        <h3>{title}</h3>
        {message && <p>{message}</p>}
      </div>
    </div>
  );
}
