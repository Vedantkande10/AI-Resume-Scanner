import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { candidatesApi, errorMessage, jobsApi } from "../api";
import { Chip, ErrorBox, JobPicker, PageHeader, ScoreBar, Spinner, StatusBadge } from "../components/ui";

const HEADINGS = ["Rank", "Candidate", "Email", "Skills", "Experience", "Match", "Status", "Actions"];

export default function Ranking() {
  const [jobId, setJobId] = useState(null);
  const [minScore, setMinScore] = useState("");
  const [skill, setSkill] = useState("");
  const [sortBy, setSortBy] = useState("score");
  const [rows, setRows] = useState(null);
  const [error, setError] = useState("");
  const [busyId, setBusyId] = useState(null);

  const load = useCallback(() => {
    if (!jobId) return;
    setError("");
    jobsApi
      .ranking(jobId, { min_score: Number(minScore) || 0, skill: skill.trim() || undefined, sort_by: sortBy })
      .then(setRows)
      .catch((e) => setError(errorMessage(e)));
  }, [jobId, minScore, skill, sortBy]);

  useEffect(() => {
    load();
  }, [load]);

  const toggleShortlist = async (c) => {
    setBusyId(c.id);
    try {
      await candidatesApi.setStatus(c.id, c.status === "shortlisted" ? "new" : "shortlisted");
      load();
    } catch (e) {
      setError(errorMessage(e));
    } finally {
      setBusyId(null);
    }
  };

  const remove = async (c) => {
    if (!window.confirm(`Delete ${c.name || c.filename}? This removes the stored resume text.`)) return;
    setBusyId(c.id);
    try {
      await candidatesApi.remove(c.id);
      load();
    } catch (e) {
      setError(errorMessage(e));
    } finally {
      setBusyId(null);
    }
  };

  return (
    <>
      <PageHeader title="Candidate Ranking" subtitle="Candidates sorted by match score for the selected job.">
        <JobPicker value={jobId} onChange={setJobId} />
      </PageHeader>

      <div className="card mb-6 grid gap-4 sm:grid-cols-3">
        <div>
          <label className="label">Minimum match %</label>
          <input className="input" type="number" min="0" max="100" value={minScore}
            onChange={(e) => setMinScore(e.target.value)} placeholder="0" />
        </div>
        <div>
          <label className="label">Has skill</label>
          <input className="input" value={skill} onChange={(e) => setSkill(e.target.value)} placeholder="e.g. python" />
        </div>
        <div>
          <label className="label">Sort by</label>
          <select className="input" value={sortBy} onChange={(e) => setSortBy(e.target.value)}>
            <option value="score">Match score</option>
            <option value="experience">Experience</option>
          </select>
        </div>
      </div>

      <ErrorBox message={error} />

      {!jobId ? (
        <div className="card text-center text-sm text-slate-500">Create a job description first.</div>
      ) : !rows ? (
        <Spinner />
      ) : rows.length === 0 ? (
        <div className="card text-center text-sm text-slate-500">No candidates match these filters.</div>
      ) : (
        <div className="card overflow-x-auto p-0">
          <table className="w-full min-w-[960px]">
            <thead className="border-b border-slate-200 bg-slate-50">
              <tr>
                {HEADINGS.map((h) => (
                  <th key={h} className="th">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {rows.map((c) => (
                <tr key={c.id} className="hover:bg-slate-50">
                  <td className="td font-semibold">#{c.rank}</td>
                  <td className="td font-medium">{c.name || c.filename}</td>
                  <td className="td">{c.email || "—"}</td>
                  <td className="td">
                    <div className="flex flex-wrap gap-1">
                      {c.skills.slice(0, 4).map((s) => (
                        <Chip key={s}>{s}</Chip>
                      ))}
                      {c.skills.length > 4 && <Chip tone="slate">+{c.skills.length - 4}</Chip>}
                    </div>
                  </td>
                  <td className="td">{c.years_experience} yrs</td>
                  <td className="td"><ScoreBar value={c.overall_score} /></td>
                  <td className="td"><StatusBadge status={c.status} /></td>
                  <td className="td">
                    <div className="flex flex-wrap gap-2">
                      <Link className="btn-ghost" to={`/candidates/${c.id}`}>View</Link>
                      <button className="btn-ghost" disabled={busyId === c.id} onClick={() => toggleShortlist(c)}>
                        {c.status === "shortlisted" ? "Unshortlist" : "Shortlist"}
                      </button>
                      <button className="btn-ghost text-red-600" disabled={busyId === c.id} onClick={() => remove(c)}>
                        Delete
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </>
  );
}
