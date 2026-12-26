import { useEffect, useState } from "react";
import { errorMessage, jobsApi } from "../api";

export function Spinner({ label = "Loading…" }) {
  return (
    <div className="flex items-center justify-center gap-3 py-10 text-sm text-slate-500">
      <span className="h-5 w-5 animate-spin rounded-full border-2 border-blue-600 border-t-transparent" />
      {label}
    </div>
  );
}

export function ErrorBox({ message }) {
  if (!message) return null;
  return <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">{message}</div>;
}

export function PageHeader({ title, subtitle, children }) {
  return (
    <div className="mb-6 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight">{title}</h1>
        {subtitle && <p className="mt-1 text-sm text-slate-500">{subtitle}</p>}
      </div>
      {children}
    </div>
  );
}

export function StatCard({ label, value }) {
  return (
    <div className="card">
      <p className="text-sm text-slate-500">{label}</p>
      <p className="mt-2 bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-3xl font-semibold text-transparent">
        {value}
      </p>
    </div>
  );
}

export function ScoreBar({ value }) {
  const v = Math.max(0, Math.min(100, Number(value) || 0));
  return (
    <div className="flex items-center gap-2">
      <div className="h-2 w-24 overflow-hidden rounded-full bg-slate-100">
        <div className="h-full rounded-full bg-gradient-to-r from-blue-600 to-purple-600" style={{ width: `${v}%` }} />
      </div>
      <span className="text-sm font-semibold">{v.toFixed(1)}%</span>
    </div>
  );
}

export function Chip({ children, tone = "blue" }) {
  const tones = {
    blue: "bg-blue-50 text-blue-700",
    slate: "bg-slate-100 text-slate-600",
    green: "bg-green-50 text-green-700",
    red: "bg-red-50 text-red-700",
  };
  return <span className={`inline-block rounded-md px-2 py-0.5 text-xs font-medium ${tones[tone]}`}>{children}</span>;
}

export function StatusBadge({ status }) {
  const styles = {
    shortlisted: "bg-green-100 text-green-700",
    rejected: "bg-red-100 text-red-700",
    new: "bg-slate-100 text-slate-600",
  };
  return (
    <span className={`rounded-full px-2.5 py-0.5 text-xs font-medium ${styles[status] || styles.new}`}>
      {status}
    </span>
  );
}

// Dropdown of saved job descriptions. Selects the first job automatically.
export function JobPicker({ value, onChange }) {
  const [jobs, setJobs] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    jobsApi.list().then(setJobs).catch((e) => setError(errorMessage(e)));
  }, []);

  useEffect(() => {
    if (jobs?.length && value == null) onChange(jobs[0].id);
  }, [jobs, value, onChange]);

  if (error) return <ErrorBox message={error} />;
  if (!jobs) return <span className="text-sm text-slate-400">Loading jobs…</span>;
  if (!jobs.length) {
    return <span className="text-sm text-slate-500">No job descriptions yet. Create one on the Job Descriptions page.</span>;
  }
  return (
    <select className="input max-w-xs" value={value ?? ""} onChange={(e) => onChange(Number(e.target.value))}>
      {jobs.map((j) => (
        <option key={j.id} value={j.id}>
          {j.title}
          {j.company ? ` · ${j.company}` : ""}
        </option>
      ))}
    </select>
  );
}
