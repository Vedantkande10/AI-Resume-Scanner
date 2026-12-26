import { useEffect, useState } from "react";
import {
  Bar, BarChart, CartesianGrid, Cell, Legend, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from "recharts";
import { errorMessage, jobsApi, statsApi } from "../api";
import { ErrorBox, JobPicker, PageHeader } from "../components/ui";

const STATUS_COLORS = { new: "#94a3b8", shortlisted: "#16a34a", rejected: "#dc2626" };

function ChartCard({ title, message, children }) {
  return (
    <div className="card">
      <h2 className="mb-4 text-base font-semibold">{title}</h2>
      {message ? <p className="py-20 text-center text-sm text-slate-500">{message}</p> : <div className="h-72">{children}</div>}
    </div>
  );
}

const jobMessage = (jobId, rows) =>
  !jobId ? "Select a job to see its charts." : !rows ? "Loading…" : rows.length === 0 ? "No candidates for this job yet." : "";

export default function Analytics() {
  const [jobId, setJobId] = useState(null);
  const [rows, setRows] = useState(null);
  const [stats, setStats] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    statsApi.get().then(setStats).catch((e) => setError(errorMessage(e)));
  }, []);

  useEffect(() => {
    if (!jobId) return;
    setRows(null);
    jobsApi.ranking(jobId).then(setRows).catch((e) => setError(errorMessage(e)));
  }, [jobId]);

  const list = rows || [];
  const distribution = stats ? Object.entries(stats.score_distribution).map(([range, count]) => ({ range, count })) : [];
  const scoreData = list.slice(0, 10).map((c) => ({ name: c.name || c.filename, score: c.overall_score }));

  const skillCounts = {};
  list.forEach((c) => c.skills.forEach((s) => { skillCounts[s] = (skillCounts[s] || 0) + 1; }));
  const skillData = Object.entries(skillCounts)
    .sort((a, b) => b[1] - a[1])
    .slice(0, 8)
    .map(([name, count]) => ({ name, count }));

  const buckets = [["0–1 yrs", 0, 1], ["1–3 yrs", 1, 3], ["3–5 yrs", 3, 5], ["5+ yrs", 5, Infinity]];
  const expData = buckets.map(([name, lo, hi]) => ({
    name,
    count: list.filter((c) => c.years_experience >= lo && c.years_experience < hi).length,
  }));

  const statusCounts = {};
  list.forEach((c) => { statusCounts[c.status] = (statusCounts[c.status] || 0) + 1; });
  const statusData = Object.entries(statusCounts).map(([name, value]) => ({ name, value }));

  const message = jobMessage(jobId, rows);

  return (
    <>
      <PageHeader title="Analytics" subtitle="Charts built from stored analysis results.">
        <JobPicker value={jobId} onChange={setJobId} />
      </PageHeader>
      <ErrorBox message={error} />

      <div className="grid gap-6 lg:grid-cols-2">
        <ChartCard title="Match score distribution (all jobs)" message={!stats ? "Loading…" : stats.total_candidates === 0 ? "No resumes analyzed yet." : ""}>
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={distribution}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} />
              <XAxis dataKey="range" />
              <YAxis allowDecimals={false} />
              <Tooltip />
              <Bar dataKey="count" name="Candidates" fill="#7c3aed" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard title="Candidate match scores (top 10)" message={message}>
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={scoreData} layout="vertical" margin={{ left: 10, right: 20 }}>
              <CartesianGrid strokeDasharray="3 3" horizontal={false} />
              <XAxis type="number" domain={[0, 100]} unit="%" />
              <YAxis type="category" dataKey="name" width={130} />
              <Tooltip formatter={(v) => `${v}%`} />
              <Bar dataKey="score" name="Match" fill="#2563eb" radius={[0, 6, 6, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard title="Skills distribution" message={message}>
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={skillData}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} />
              <XAxis dataKey="name" />
              <YAxis allowDecimals={false} />
              <Tooltip />
              <Bar dataKey="count" name="Candidates" fill="#2563eb" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard title="Experience distribution" message={message}>
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={expData}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} />
              <XAxis dataKey="name" />
              <YAxis allowDecimals={false} />
              <Tooltip />
              <Bar dataKey="count" name="Candidates" fill="#a855f7" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard title="Shortlisted vs other candidates" message={message}>
          <ResponsiveContainer width="100%" height="100%">
            <PieChart>
              <Pie data={statusData} dataKey="value" nameKey="name" outerRadius={100} label>
                {statusData.map((d) => (
                  <Cell key={d.name} fill={STATUS_COLORS[d.name] || "#94a3b8"} />
                ))}
              </Pie>
              <Tooltip />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        </ChartCard>
      </div>
    </>
  );
}
