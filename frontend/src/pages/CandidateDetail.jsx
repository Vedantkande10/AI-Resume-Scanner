import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { candidatesApi, errorMessage } from "../api";
import { Chip, ErrorBox, PageHeader, Spinner, StatusBadge } from "../components/ui";

const LABELS = {
  skills: "Skills",
  experience: "Experience",
  education: "Education",
  projects: "Projects",
  certifications: "Certifications",
};

const Section = ({ title, children }) => (
  <div className="card">
    <h2 className="mb-4 text-base font-semibold">{title}</h2>
    {children}
  </div>
);

const Field = ({ label, value }) => (
  <div>
    <p className="text-xs uppercase tracking-wide text-slate-400">{label}</p>
    <p className="mt-0.5 text-sm font-medium">{value === "" || value == null ? "—" : value}</p>
  </div>
);

const Empty = ({ children }) => <p className="text-sm text-slate-500">{children}</p>;

export default function CandidateDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [c, setC] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    setC(null);
    setError("");
    candidatesApi.get(id).then(setC).catch((e) => setError(errorMessage(e)));
  }, [id]);

  const toggle = async () => {
    setBusy(true);
    try {
      setC(await candidatesApi.setStatus(c.id, c.status === "shortlisted" ? "new" : "shortlisted"));
    } catch (e) {
      setError(errorMessage(e));
    } finally {
      setBusy(false);
    }
  };

  const remove = async () => {
    if (!window.confirm("Delete this candidate and the stored resume text?")) return;
    setBusy(true);
    try {
      await candidatesApi.remove(c.id);
      navigate("/ranking");
    } catch (e) {
      setError(errorMessage(e));
      setBusy(false);
    }
  };

  if (error && !c) {
    return (
      <>
        <ErrorBox message={error} />
        <Link className="mt-4 inline-block text-sm text-blue-600" to="/ranking">Back to ranking</Link>
      </>
    );
  }
  if (!c) return <Spinner />;

  const a = c.analysis;
  const education = c.education ? c.education.split("; ") : [];
  const certs = c.certifications ? c.certifications.split("; ") : [];

  return (
    <>
      <PageHeader title={c.name || c.filename} subtitle={c.email || "No email found in resume"}>
        <div className="flex flex-wrap items-center gap-2">
          <StatusBadge status={c.status} />
          <button className="btn-primary" disabled={busy} onClick={toggle}>
            {c.status === "shortlisted" ? "Remove from shortlist" : "Shortlist candidate"}
          </button>
          <button className="btn-ghost text-red-600" disabled={busy} onClick={remove}>Delete</button>
        </div>
      </PageHeader>
      <ErrorBox message={error} />

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="space-y-6 lg:col-span-2">
          <Section title="Personal information">
            <div className="grid gap-4 sm:grid-cols-2">
              <Field label="Name" value={c.name} />
              <Field label="Email" value={c.email} />
              <Field label="Phone" value={c.phone} />
              <Field label="Resume file" value={c.filename} />
              <Field label="Uploaded" value={new Date(c.uploaded_at).toLocaleString()} />
            </div>
          </Section>

          <Section title="Education">
            {education.length ? (
              <ul className="list-disc space-y-1 pl-5 text-sm">
                {education.map((e, i) => <li key={i}>{e}</li>)}
              </ul>
            ) : (
              <Empty>No degree lines found in the resume.</Empty>
            )}
          </Section>

          <Section title="Technical skills">
            <div className="flex flex-wrap gap-2">
              {c.skills.length ? c.skills.map((s) => <Chip key={s}>{s}</Chip>) : <Empty>No known skills found.</Empty>}
            </div>
          </Section>

          <Section title="Experience and projects">
            <div className="grid gap-4 sm:grid-cols-3">
              <Field label="Years of experience" value={`${c.years_experience} yrs`} />
              <Field label="Project mentions" value={c.projects_count} />
              <Field label="Certification lines" value={certs.length} />
            </div>
            {certs.length > 0 && (
              <ul className="mt-4 list-disc space-y-1 pl-5 text-sm">
                {certs.map((cert, i) => <li key={i}>{cert}</li>)}
              </ul>
            )}
          </Section>

          <Section title="Skill match">
            <div className="grid gap-6 sm:grid-cols-2">
              <div>
                <p className="mb-2 text-sm font-medium text-green-700">Matching skills</p>
                <div className="flex flex-wrap gap-2">
                  {a.matched_skills.length ? a.matched_skills.map((s) => <Chip key={s} tone="green">{s}</Chip>) : <Empty>None</Empty>}
                </div>
              </div>
              <div>
                <p className="mb-2 text-sm font-medium text-red-700">Missing required skills</p>
                <div className="flex flex-wrap gap-2">
                  {a.missing_skills.length ? a.missing_skills.map((s) => <Chip key={s} tone="red">{s}</Chip>) : <Empty>None</Empty>}
                </div>
              </div>
            </div>
          </Section>

          <Section title="Strengths">
            {a.strengths.length ? (
              <ul className="list-disc space-y-1 pl-5 text-sm">
                {a.strengths.map((s, i) => <li key={i}>{s}</li>)}
              </ul>
            ) : (
              <Empty>No strengths recorded for this job.</Empty>
            )}
          </Section>

          <Section title="AI recommendations">
            <Empty>
              AI-generated recommendations are not available yet because the backend does not include the LLM layer.
              The scores and skill lists on this page are rule-based and come from the resume text, not from an AI model.
            </Empty>
          </Section>

          <details className="card">
            <summary className="cursor-pointer text-base font-semibold">Extracted resume text</summary>
            <pre className="mt-4 max-h-96 overflow-auto whitespace-pre-wrap text-xs text-slate-600">{c.raw_text}</pre>
          </details>
        </div>

        <div className="space-y-6">
          <Section title="Match score">
            <p className="bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-4xl font-semibold text-transparent">
              {a.overall.toFixed(1)}%
            </p>
            <p className="mt-2 text-xs text-slate-500">{a.method}</p>
            <div className="mt-5 space-y-3">
              {Object.entries(LABELS).map(([key, label]) => (
                <div key={key}>
                  <div className="flex justify-between text-sm">
                    <span>{label}</span>
                    <span className="text-slate-500">{a.components[key]}% · weight {a.weights[key]}</span>
                  </div>
                  <div className="mt-1 h-2 rounded-full bg-slate-100">
                    <div className="h-full rounded-full bg-gradient-to-r from-blue-600 to-purple-600" style={{ width: `${a.components[key]}%` }} />
                  </div>
                </div>
              ))}
            </div>
          </Section>
        </div>
      </div>
    </>
  );
}
