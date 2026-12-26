import { useEffect, useState } from "react";
import { errorMessage, jobsApi } from "../api";
import { Chip, ErrorBox, PageHeader, Spinner } from "../components/ui";

const EDUCATION = ["", "Diploma", "Bachelor", "Master", "PhD"];
const EMPTY = {
  title: "", company: "", description: "", required: "", preferred: "",
  min_experience: "0", education_requirement: "",
};
const splitList = (s) => s.split(",").map((x) => x.trim()).filter(Boolean);

export default function Jobs() {
  const [jobs, setJobs] = useState(null);
  const [form, setForm] = useState(EMPTY);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const load = () => jobsApi.list().then(setJobs).catch((e) => setError(errorMessage(e)));
  useEffect(() => {
    load();
  }, []);

  const set = (key) => (e) => setForm((f) => ({ ...f, [key]: e.target.value }));

  const save = async (e) => {
    e.preventDefault();
    setError("");
    setSuccess("");
    if (form.title.trim().length < 2) return setError("Job title must be at least 2 characters.");
    const required = splitList(form.required);
    if (!required.length) return setError("Add at least one required skill.");
    setSaving(true);
    try {
      await jobsApi.create({
        title: form.title.trim(),
        company: form.company.trim(),
        description: form.description.trim(),
        required_skills: required,
        preferred_skills: splitList(form.preferred),
        min_experience: Number(form.min_experience) || 0,
        education_requirement: form.education_requirement,
      });
      setForm(EMPTY);
      setSuccess("Job description saved.");
      await load();
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  const remove = async (job) => {
    if (!window.confirm(`Delete "${job.title}" and all its candidates?`)) return;
    try {
      await jobsApi.remove(job.id);
      await load();
    } catch (err) {
      setError(errorMessage(err));
    }
  };

  return (
    <>
      <PageHeader title="Job Descriptions" subtitle="Define the role and skills that resumes are scored against." />
      <div className="grid gap-6 xl:grid-cols-5">
        <form onSubmit={save} className="card space-y-4 xl:col-span-3">
          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="label">Job title *</label>
              <input className="input" value={form.title} onChange={set("title")} placeholder="Software Developer" />
            </div>
            <div>
              <label className="label">Company</label>
              <input className="input" value={form.company} onChange={set("company")} placeholder="Company name" />
            </div>
          </div>
          <div>
            <label className="label">Description</label>
            <textarea className="input min-h-[100px]" value={form.description} onChange={set("description")}
              placeholder="Responsibilities and context for the role" />
          </div>
          <div>
            <label className="label">Required skills * (comma-separated)</label>
            <input className="input" value={form.required} onChange={set("required")}
              placeholder="Python, JavaScript, React, SQL, Git, REST API" />
          </div>
          <div>
            <label className="label">Preferred skills (comma-separated)</label>
            <input className="input" value={form.preferred} onChange={set("preferred")} placeholder="Docker, AWS" />
          </div>
          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="label">Minimum experience (years)</label>
              <input className="input" type="number" min="0" max="50" step="0.5"
                value={form.min_experience} onChange={set("min_experience")} />
            </div>
            <div>
              <label className="label">Education requirement</label>
              <select className="input" value={form.education_requirement} onChange={set("education_requirement")}>
                {EDUCATION.map((e) => (
                  <option key={e} value={e}>{e || "Any"}</option>
                ))}
              </select>
            </div>
          </div>
          <ErrorBox message={error} />
          {success && (
            <div className="rounded-lg border border-green-200 bg-green-50 px-4 py-3 text-sm text-green-700">{success}</div>
          )}
          <button className="btn-primary" type="submit" disabled={saving}>
            {saving ? "Saving…" : "Save job description"}
          </button>
        </form>

        <div className="card xl:col-span-2">
          <h2 className="mb-4 text-base font-semibold">Saved jobs</h2>
          {!jobs ? (
            <Spinner />
          ) : jobs.length === 0 ? (
            <p className="text-sm text-slate-500">No job descriptions yet.</p>
          ) : (
            <ul className="divide-y divide-slate-100">
              {jobs.map((job) => (
                <li key={job.id} className="py-4">
                  <div className="flex items-start justify-between gap-3">
                    <div className="min-w-0">
                      <p className="font-medium">{job.title}</p>
                      <p className="text-xs text-slate-500">
                        {job.company || "No company"} · {job.min_experience} yrs min · {job.candidate_count} candidates
                      </p>
                      <div className="mt-2 flex flex-wrap gap-1">
                        {job.required_skills.map((s) => (
                          <Chip key={s}>{s}</Chip>
                        ))}
                      </div>
                    </div>
                    <button className="btn-ghost text-red-600" onClick={() => remove(job)}>Delete</button>
                  </div>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </>
  );
}
