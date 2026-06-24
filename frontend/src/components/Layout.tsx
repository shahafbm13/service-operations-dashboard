import { ReactNode } from 'react';
import { Link, useLocation } from 'react-router-dom';
import './Layout.css';

interface LayoutProps {
  children: ReactNode;
}

export function Layout({ children }: LayoutProps) {
  const location = useLocation();

  const navLink = (path: string, label: string) => (
    <Link to={path} className={location.pathname === path ? 'nav-link active' : 'nav-link'}>
      {label}
    </Link>
  );

  return (
    <div className="layout">
      <header className="header">
        <div className="header-inner">
          <div className="brand">
            <span className="brand-icon">◈</span>
            <div>
              <h1>Service Operations</h1>
              <p>Internal issue tracking & prioritization</p>
            </div>
          </div>
          <nav className="nav">
            {navLink('/', 'Overview')}
            {navLink('/issues', 'Issues')}
          </nav>
        </div>
      </header>
      <main className="main">{children}</main>
    </div>
  );
}
