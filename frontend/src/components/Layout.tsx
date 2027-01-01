import {
  BarChart3,
  CircleHelp,
  History,
  LayoutDashboard,
  MessageSquareText,
  Upload,
  type LucideIcon,
} from "lucide-react";
import type { Page, Sentiment } from "../types";
import type { ThemeMode } from "../lib/theme";

const navigation: Array<{ page: Page; icon: LucideIcon }> = [
  { page: "Dashboard", icon: LayoutDashboard },
  { page: "Analyze Review", icon: MessageSquareText },
  { page: "Batch Analysis", icon: Upload },
  { page: "Analysis History", icon: History },
  { page: "About Model", icon: CircleHelp },
];

const headings: Record<Page, { eyebrow: string; description: string }> = {
  Dashboard: { eyebrow: "Workspace overview", description: "Model performance and analysis activity from this browser." },
  "Analyze Review": { eyebrow: "Single review", description: "Classify a movie review with the saved sentiment model." },
  "Batch Analysis": { eyebrow: "Multiple reviews", description: "Analyze up to 20 movie reviews from text or a CSV file." },
  "Analysis History": { eyebrow: "Saved locally", description: "Predictions stored in this browser on this device." },
  "About Model": { eyebrow: "Model card", description: "Dataset, method, and evaluation behind the predictions." },
};

export function Sidebar({ page, onNavigate, health, connection }: { page: Page; onNavigate: (page: Page) => void; health: { status: "ok"; model: "ready" } | null; connection: "checking" | "ready" | "offline" }) {
  return (
    <aside className="sidebar">
      <a className="brand" href="#dashboard" onClick={(event) => { event.preventDefault(); onNavigate("Dashboard"); }}>
        <span className="brand-mark"><img src="/sentimentai-logo.svg" alt="" /></span>
        <span>SentimentAI</span>
      </a>
      <p className="workspace-label">Workspace</p>
      <nav className="navigation" aria-label="Main navigation">
        {navigation.map(({ page: target, icon: Icon }) => (
          <button key={target} type="button" className={`nav-item${page === target ? " active" : ""}`} aria-current={page === target ? "page" : undefined} onClick={() => onNavigate(target)}>
            <Icon aria-hidden="true" /><span>{target}</span>
          </button>
        ))}
      </nav>
      <div className="sidebar-bottom">
        <div className="sidebar-model"><span className={`status-dot ${connection === "ready" ? "ready" : connection === "offline" ? "offline" : "waiting"}`} />
          <span><strong>{connection === "ready" ? "Model ready" : connection === "offline" ? "API offline" : "Connecting to model"}</strong><small>Logistic Regression · TF-IDF</small></span>
        </div>
        <p className="sidebar-footnote">IMDb review sentiment analysis</p>
      </div>
    </aside>
  );
}

export function PageHeading({ page, connection, theme, onThemeChange }: { page: Page; connection: "checking" | "ready" | "offline"; theme: ThemeMode; onThemeChange: (theme: ThemeMode) => void }) {
  const copy = headings[page];
  return (
    <header className="page-header">
      <div className="page-title">
        <div className="eyebrow">{copy.eyebrow}</div>
        <h1>{page}</h1>
        <p>{copy.description}</p>
      </div>
      <div className="page-header-actions">
        <label className="theme-control">
          <span>Theme</span>
          <select className="theme-select" value={theme} onChange={(event) => onThemeChange(event.target.value as ThemeMode)}>
            <option value="system">System</option>
            <option value="light">Light</option>
            <option value="dark">Dark</option>
          </select>
        </label>
        <div className={`status-pill${connection === "ready" ? " is-ready" : connection === "offline" ? " is-offline" : ""}`} role="status">
          <span className={`status-dot ${connection === "ready" ? "ready" : connection === "offline" ? "offline" : "waiting"}`} />
          {connection === "ready" ? "Prediction API online" : connection === "offline" ? "Prediction API offline" : "Checking prediction API"}
        </div>
      </div>
    </header>
  );
}

export function SentimentBadge({ sentiment }: { sentiment: Sentiment }) {
  return <span className={`sentiment-badge ${sentiment}`}><span className="status-dot" />{sentiment[0].toUpperCase() + sentiment.slice(1)}</span>;
}

export function EmptyState({ title, children }: { title: string; children: React.ReactNode }) {
  return <div className="empty-state"><div className="empty-mark"><BarChart3 aria-hidden="true" /></div><h3>{title}</h3><p>{children}</p></div>;
}
