import { Activity, ArrowRight, Eye, EyeOff, LoaderCircle, LockKeyhole, Mail, UserRound } from "lucide-react";
import { useState, type FormEvent, type ReactNode } from "react";
import { useAuth } from "../auth/AuthContext";

function AuthBrand() {
  return <div className="auth-brand"><span className="brand-mark"><Activity aria-hidden="true" /></span><span>SentimentAI</span></div>;
}

function PasswordField({ id, label, value, onChange, autoComplete }: {
  id: string;
  label: string;
  value: string;
  onChange: (value: string) => void;
  autoComplete: string;
}) {
  const [visible, setVisible] = useState(false);
  return (
    <label className="auth-field" htmlFor={id}>
      <span>{label}</span>
      <span className="auth-input-wrap">
        <LockKeyhole aria-hidden="true" />
        <input id={id} type={visible ? "text" : "password"} value={value} onChange={(event) => onChange(event.target.value)} autoComplete={autoComplete} required />
        <button className="password-toggle" type="button" aria-label={visible ? `Hide ${label.toLowerCase()}` : `Show ${label.toLowerCase()}`} onClick={() => setVisible((current) => !current)}>
          {visible ? <EyeOff aria-hidden="true" /> : <Eye aria-hidden="true" />}
        </button>
      </span>
    </label>
  );
}

function AuthError({ message }: { message: string }) {
  return message ? <div className="auth-error" role="alert">{message}</div> : null;
}

export function LoginPage({ onSuccess, successMessage = "" }: { onSuccess: () => void; successMessage?: string }) {
  const { login } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setLoading(true);
    try {
      await login({ email: email.trim(), password });
      onSuccess();
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Sign in could not be completed.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <AuthFrame eyebrow="Welcome back" title="Sign in to SentimentAI" description="Continue to your review analysis workspace.">
      <form className="auth-form" onSubmit={(event) => void submit(event)}>
        {successMessage && <div className="auth-success" role="status">{successMessage}</div>}
        <label className="auth-field" htmlFor="login-email"><span>Email</span><span className="auth-input-wrap"><Mail aria-hidden="true" /><input id="login-email" type="email" value={email} onChange={(event) => setEmail(event.target.value)} autoComplete="email" required /></span></label>
        <PasswordField id="login-password" label="Password" value={password} onChange={setPassword} autoComplete="current-password" />
        <AuthError message={error} />
        <button type="submit" className="primary-button auth-submit" disabled={loading}>{loading ? <LoaderCircle className="spin" /> : null}<span>{loading ? "Signing in…" : "Sign in"}</span>{!loading && <ArrowRight className="action-arrow" />}</button>
      </form>
      <p className="auth-switch">New to SentimentAI? <a href="#/register">Create an account</a></p>
    </AuthFrame>
  );
}

export function RegistrationPage({ onSuccess }: { onSuccess: () => void }) {
  const { register } = useAuth();
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    if (password !== confirmPassword) return setError("Passwords do not match.");
    setLoading(true);
    try {
      await register({ fullName: fullName.trim(), email: email.trim(), password });
      onSuccess();
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Registration could not be completed.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <AuthFrame eyebrow="Get started" title="Create your account" description="Set up your workspace for movie review analysis.">
      <form className="auth-form" onSubmit={(event) => void submit(event)}>
        <label className="auth-field" htmlFor="register-name"><span>Full name</span><span className="auth-input-wrap"><UserRound aria-hidden="true" /><input id="register-name" type="text" value={fullName} onChange={(event) => setFullName(event.target.value)} autoComplete="name" required /></span></label>
        <label className="auth-field" htmlFor="register-email"><span>Email</span><span className="auth-input-wrap"><Mail aria-hidden="true" /><input id="register-email" type="email" value={email} onChange={(event) => setEmail(event.target.value)} autoComplete="email" required /></span></label>
        <PasswordField id="register-password" label="Password" value={password} onChange={setPassword} autoComplete="new-password" />
        <PasswordField id="confirm-password" label="Confirm password" value={confirmPassword} onChange={setConfirmPassword} autoComplete="new-password" />
        <AuthError message={error} />
        <button type="submit" className="primary-button auth-submit" disabled={loading}>{loading ? <LoaderCircle className="spin" /> : null}<span>{loading ? "Creating account…" : "Create account"}</span>{!loading && <ArrowRight className="action-arrow" />}</button>
      </form>
      <p className="auth-switch">Already have an account? <a href="#/login">Sign in</a></p>
    </AuthFrame>
  );
}

function AuthFrame({ eyebrow, title, description, children }: { eyebrow: string; title: string; description: string; children: ReactNode }) {
  return (
    <main className="auth-shell">
      <section className="auth-card">
        <AuthBrand />
        <div className="auth-heading"><div className="eyebrow">{eyebrow}</div><h1>{title}</h1><p>{description}</p></div>
        {children}
        <div className="auth-note"><span className="status-dot waiting" />Your access token is kept in this browser tab session and is never stored with your password.</div>
      </section>
      <p className="auth-footer">SentimentAI <span>·</span> IMDb review sentiment analysis</p>
    </main>
  );
}
