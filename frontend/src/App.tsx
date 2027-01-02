import { useEffect, useState } from "react";
import { getHealth } from "./api/client";
import { PageHeading, Sidebar } from "./components/Layout";
import { AnalyzeReview } from "./pages/AnalyzeReview";
import { AnalysisHistory } from "./pages/AnalysisHistory";
import { AboutModel } from "./pages/AboutModel";
import { BatchAnalysis } from "./pages/BatchAnalysis";
import { Dashboard } from "./pages/Dashboard";
import { LandingPage } from "./pages/LandingPage";
import { loadHistory, saveHistory } from "./lib/history";
import { applyThemePreference, readThemePreference } from "./lib/theme";
import type { Analysis, Health, Page, Prediction } from "./types";

type Connection = "checking" | "ready" | "offline";

export default function App() {
  if (window.location.pathname === "/") return <LandingPage />;
  return <PredictionApp />;
}

function pageForPath(pathname: string): Page {
  if (pathname === "/predict/dashboard") return "Dashboard";
  if (pathname === "/predict/batch") return "Batch Analysis";
  if (pathname === "/predict/history") return "Analysis History";
  if (pathname === "/predict/about") return "About Model";
  return "Analyze Review";
}

function pathForPage(page: Page): string {
  if (page === "Dashboard") return "/predict/dashboard";
  if (page === "Batch Analysis") return "/predict/batch";
  if (page === "Analysis History") return "/predict/history";
  if (page === "About Model") return "/predict/about";
  return "/predict";
}

function PredictionApp() {
  const page = pageForPath(window.location.pathname);
  const [history, setHistory] = useState<Analysis[]>(loadHistory);
  const [health, setHealth] = useState<Health | null>(null);
  const [connection, setConnection] = useState<Connection>("checking");
  const [theme, setTheme] = useState(readThemePreference);

  useEffect(() => {
    let active = true;
    getHealth().then((value) => {
      if (active) {
        setHealth(value);
        setConnection("ready");
      }
    }).catch(() => {
      if (active) {
        setHealth(null);
        setConnection("offline");
      }
    });
    return () => { active = false; };
  }, []);

  useEffect(() => saveHistory(history), [history]);
  useEffect(() => applyThemePreference(theme), [theme]);

  function saveAnalysis(text: string, prediction: Prediction): Analysis {
    const entry: Analysis = {
      id: crypto.randomUUID(),
      text,
      timestamp: new Date().toISOString(),
      ...prediction,
    };
    setHistory((current) => [entry, ...current]);
    return entry;
  }

  function saveBatch(rows: Array<{ text: string; prediction: Prediction; timestamp: string }>) {
    const entries = rows.map(({ text, prediction, timestamp }) => ({
      id: crypto.randomUUID(),
      text,
      timestamp,
      ...prediction,
    }));
    setHistory((current) => [...entries, ...current]);
  }

  function navigateToPage(nextPage: Page) {
    const nextPath = pathForPage(nextPage);
    if (nextPath !== window.location.pathname) window.location.assign(nextPath);
  }

  return (
    <div className="app-shell">
      <Sidebar page={page} onNavigate={navigateToPage} health={health} connection={connection} />
      <main className="main-area">
        <div className="main-inner">
          <div className="breadcrumb"><span>SentimentAI</span><span className="breadcrumb-separator">/</span><span>{page}</span></div>
          <PageHeading page={page} connection={connection} theme={theme} onThemeChange={setTheme} />
          {page === "Dashboard" && <Dashboard history={history} onNavigate={navigateToPage} />}
          {page === "Analyze Review" && <AnalyzeReview onSave={saveAnalysis} />}
          {page === "Batch Analysis" && <BatchAnalysis onSaveBatch={saveBatch} />}
          {page === "Analysis History" && <AnalysisHistory history={history} onClear={() => setHistory([])} />}
          {page === "About Model" && <AboutModel />}
          <footer className="app-footer"><span>SentimentAI</span><span>TF-IDF · Logistic Regression · IMDb</span></footer>
        </div>
      </main>
    </div>
  );
}
