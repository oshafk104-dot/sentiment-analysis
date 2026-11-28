import { useEffect, useState } from "react";
import { getHealth } from "./api/client";
import { PageHeading, Sidebar } from "./components/Layout";
import { AnalyzeReview } from "./pages/AnalyzeReview";
import { AnalysisHistory } from "./pages/AnalysisHistory";
import { AboutModel } from "./pages/AboutModel";
import { BatchAnalysis } from "./pages/BatchAnalysis";
import { Dashboard } from "./pages/Dashboard";
import { LoginPage, RegistrationPage } from "./pages/AuthPages";
import { useAuth } from "./auth/AuthContext";
import { getUsableAccessToken } from "./auth/tokenStorage";
import { loadHistory, saveHistory } from "./lib/history";
import type { Analysis, Health, Page, Prediction } from "./types";

type Connection = "checking" | "ready" | "offline";
type AuthRoute = "Login" | "Register";
type Route = Page | AuthRoute;

const routeBySlug: Record<string, Route> = {
  dashboard: "Dashboard",
  analyze: "Analyze Review",
  batch: "Batch Analysis",
  history: "Analysis History",
  about: "About Model",
  login: "Login",
  register: "Register",
};

const slugByPage: Record<Page, string> = {
  Dashboard: "dashboard",
  "Analyze Review": "analyze",
  "Batch Analysis": "batch",
  "Analysis History": "history",
  "About Model": "about",
};

function routeFromHash(): Route {
  const slug = window.location.hash.replace(/^#\/?/, "").split("?")[0] || "dashboard";
  return routeBySlug[slug] ?? "Dashboard";
}

export default function App() {
  const { status, isAuthenticated, logout } = useAuth();
  const [route, setRoute] = useState<Route>(routeFromHash);
  const [returnPage, setReturnPage] = useState<Page>("Dashboard");
  const [loginNotice, setLoginNotice] = useState("");
  const page: Page = route === "Login" || route === "Register" ? "Dashboard" : route;
  const [history, setHistory] = useState<Analysis[]>(loadHistory);
  const [health, setHealth] = useState<Health | null>(null);
  const [connection, setConnection] = useState<Connection>("checking");

  useEffect(() => {
    function syncRoute() {
      const nextRoute = routeFromHash();
      if (nextRoute === "Analysis History" && status === "checking") {
        setRoute(nextRoute);
        return;
      }
      if (nextRoute === "Analysis History" && !isAuthenticated && !getUsableAccessToken()) {
        setReturnPage("Analysis History");
        setRoute("Login");
        window.history.replaceState(null, "", "#/login");
        return;
      }
      setRoute(nextRoute);
    }
    window.addEventListener("hashchange", syncRoute);
    if (!window.location.hash) window.history.replaceState(null, "", "#/dashboard");
    syncRoute();
    return () => window.removeEventListener("hashchange", syncRoute);
  }, [isAuthenticated, status]);

  function navigatePage(target: Page) {
    if (target === "Analysis History" && status === "checking") {
      setRoute(target);
      window.location.hash = `#/${slugByPage[target]}`;
      return;
    }
    if (target === "Analysis History" && !isAuthenticated && !getUsableAccessToken()) {
      setReturnPage(target);
      setRoute("Login");
      window.location.hash = "#/login";
      return;
    }
    setRoute(target);
    window.location.hash = `#/${slugByPage[target]}`;
  }

  function navigateAuth(target: AuthRoute) {
    setRoute(target);
    window.location.hash = target === "Login" ? "#/login" : "#/register";
  }

  function finishAuth() {
    setLoginNotice("");
    navigatePage(returnPage);
  }

  function registrationComplete() {
    setLoginNotice("Your account is ready. Sign in to continue.");
    navigateAuth("Login");
  }

  function signOut() {
    void logout().catch(() => {
      // The UI leaves the private view even when the pending backend logout
      // adapter reports that it has not been connected yet.
      navigateAuth("Login");
    });
  }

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

  if (route === "Login") return <LoginPage onSuccess={finishAuth} successMessage={loginNotice} />;
  if (route === "Register") return <RegistrationPage onSuccess={registrationComplete} />;
  if (route === "Analysis History" && status === "checking") {
    return <main className="auth-shell" role="status"><div className="loading-strip">Checking your session…</div></main>;
  }

  function saveAnalysis(text: string, prediction: Prediction): Analysis {
    const entry: Analysis = {
      id: crypto.randomUUID(),
      text,
      timestamp: new Date().toISOString(),
      ...prediction,
    };
    if (!getUsableAccessToken()) setHistory((current) => [entry, ...current]);
    return entry;
  }

  function saveBatch(rows: Array<{ text: string; prediction: Prediction; timestamp: string }>) {
    const entries = rows.map(({ text, prediction, timestamp }) => ({
      id: crypto.randomUUID(),
      text,
      timestamp,
      ...prediction,
    }));
    if (!getUsableAccessToken()) setHistory((current) => [...entries, ...current]);
  }

  return (
    <div className="app-shell">
      <Sidebar page={page} onNavigate={navigatePage} onLogin={() => navigateAuth("Login")} onLogout={signOut} isAuthenticated={isAuthenticated} health={health} connection={connection} />
      <main className="main-area">
        <div className="main-inner">
          <div className="breadcrumb"><span>SentimentAI</span><span className="breadcrumb-separator">/</span><span>{page}</span></div>
          <PageHeading page={page} connection={connection} />
          {page === "Dashboard" && <Dashboard history={history} onNavigate={navigatePage} />}
          {page === "Analyze Review" && <AnalyzeReview onSave={saveAnalysis} />}
          {page === "Batch Analysis" && <BatchAnalysis onSaveBatch={saveBatch} />}
          {page === "Analysis History" && <AnalysisHistory />}
          {page === "About Model" && <AboutModel />}
          <footer className="app-footer"><span>SentimentAI</span><span>TF-IDF · Logistic Regression · IMDb</span></footer>
        </div>
      </main>
    </div>
  );
}
