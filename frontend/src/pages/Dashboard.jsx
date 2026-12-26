import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { errorMessage, jobsApi, statsApi } from "../api";
import { ErrorBox, PageHeader, ScoreBar, Spinner, StatCard } from "../components/ui";

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [recent, setRecent] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const [s, jobs] = await Promise.all([statsApi.get(), jobsApi.list()]);
        const job = jobs.find((j) => j.candidate_count > 0); // list is newest first
        const ranked = job ? await jobsApi.ranking(job.id) : [];
        if (!cancelled) {
          setStats(s);
          setRecent({ job, candidates: ranked.slice(0, 5) });
        }
      } catch (e) {
        if (!cancelled) setError(errorMessage(e));
      }
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  const distribution = stats
    ? Object.entries(stats.score_distribution).map(([range, count]) => ({ range, count }))
    : [];

  return (
    <>
      <PageHeader title="Dashboard" subtitle="Overview of your resume analysis." />
      <ErrorBox message={error} />
      {!stats ? (
        <Spinner />
      ) : (
        <>
          <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
            <StatCard label="Resumes analyzed" value={stats.total_candidates} />
            <StatCard label="Average match" value={`${stats.average_score}%`} />
            <StatCard label="Shortlisted" value={stats.shortlisted} />
            <StatCard label="Job descriptions" value={stats.total_jobs} />
          </div>

          <div className="mt-6 grid gap-6 lg:grid-cols-5">
            <div className="card lg:col-span-3">
              <h2 className="mb-4 text-base font-semibold">Candidate match distribution</h2>
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={distribution}>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} />
                    <XAxis dataKey="range" />
                    <YAxis allowDecimals={false} />
                    <Tooltip />
                    <Bar dataKey="count" name="Candidates" fill="#7c3aed" radius={[6, 6, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="card lg:col-span-2">
              <div className="flex items-center justify-between">
                <h2 className="text-base font-semibold">Recent analysis</h2>
                <Link to="/ranking" className="text-sm font-medium text-blue-600">View all</Link>
              </div>
              {recent?.candidates?.length ? (
                <>
                  <p className="mt-1 text-xs text-slate-500">Top candidates for {recent.job.title}</p>
                  <ul className="mt-4 divide-y divide-slate-100">
                    {recent.candidates.map((c) => (
                      <li key={c.id} className="flex items-center justify-between gap-3 py-3">
                        <Link to={`/candidates/${c.id}`} className="truncate text-sm font-medium hover:text-blue-600">
                          {c.name || c.filename}
                        </Link>
                        <ScoreBar value={c.overall_score} />
                      </li>
                    ))}
                  </ul>
                </>
              ) : (
                <p className="mt-6 text-sm text-slate-500">
                  No analysis yet. <Link className="text-blue-600" to="/upload">Upload resumes</Link> to start.
                </p>
              )}
            </div>
          </div>
        </>
      )}
    </>
  );
}
