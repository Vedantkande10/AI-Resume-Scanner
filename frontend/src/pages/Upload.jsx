import { useRef, useState } from "react";
import { Link } from "react-router-dom";
import { errorMessage, jobsApi } from "../api";
import { ErrorBox, JobPicker, PageHeader, ScoreBar } from "../components/ui";

const MAX_BYTES = 5 * 1024 * 1024;
const EXTS = [".pdf", ".docx"];

export default function Upload() {
  const [jobId, setJobId] = useState(null);
  const [files, setFiles] = useState([]);
  const [dragging, setDragging] = useState(false);
  const [progress, setProgress] = useState(null);
  const [phase, setPhase] = useState("");
  const [results, setResults] = useState(null);
  const [error, setError] = useState("");
  const inputRef = useRef(null);

  const addFiles = (list) => {
    const next = Array.from(list).map((file) => {
      let problem = "";
      if (!EXTS.some((x) => file.name.toLowerCase().endsWith(x))) problem = "Only PDF and DOCX files are allowed";
      else if (file.size > MAX_BYTES) problem = "File is larger than 5 MB";
      else if (file.size === 0) problem = "File is empty";
      return { key: `${file.name}-${file.size}-${Math.random()}`, file, problem };
    });
    setFiles((prev) => [...prev, ...next]);
    setResults(null);
  };

  const removeFile = (key) => setFiles((prev) => prev.filter((f) => f.key !== key));

  const analyze = async () => {
    setError("");
    const valid = files.filter((f) => !f.problem).map((f) => f.file);
    if (!jobId) return setError("Select a job description first.");
    if (!valid.length) return setError("Add at least one valid PDF or DOCX file.");
    setResults(null);
    setPhase("Uploading");
    setProgress(0);
    try {
      const res = await jobsApi.upload(jobId, valid, (p) => {
        setProgress(p);
        if (p >= 100) setPhase("Analyzing resumes");
      });
      setResults(res);
      setFiles([]);
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setProgress(null);
      setPhase("");
    }
  };

  const busy = progress !== null;
  const validCount = files.filter((f) => !f.problem).length;

  return (
    <>
      <PageHeader title="Upload Resumes" subtitle="Add PDF or DOCX resumes, then analyze them against a job description." />

      <div className="card space-y-5">
        <div>
          <label className="label">Job description</label>
          <JobPicker value={jobId} onChange={setJobId} />
        </div>

        <div
          onClick={() => !busy && inputRef.current?.click()}
          onDragOver={(e) => {
            e.preventDefault();
            setDragging(true);
          }}
          onDragLeave={() => setDragging(false)}
          onDrop={(e) => {
            e.preventDefault();
            setDragging(false);
            if (!busy) addFiles(e.dataTransfer.files);
          }}
          className={`cursor-pointer rounded-2xl border-2 border-dashed p-10 text-center transition ${
            dragging ? "border-purple-500 bg-purple-50" : "border-slate-300 bg-slate-50 hover:border-blue-400"
          }`}
        >
          <p className="font-medium">Drag and drop resumes here, or click to browse</p>
          <p className="mt-1 text-sm text-slate-500">PDF or DOCX, up to 5 MB each</p>
        </div>
        <input
          ref={inputRef}
          type="file"
          multiple
          accept=".pdf,.docx"
          className="hidden"
          onChange={(e) => {
            addFiles(e.target.files);
            e.target.value = "";
          }}
        />

        {files.length > 0 && (
          <ul className="divide-y divide-slate-100 rounded-xl border border-slate-200">
            {files.map((f) => (
              <li key={f.key} className="flex items-center justify-between gap-4 px-4 py-3">
                <div className="min-w-0">
                  <p className="truncate text-sm font-medium">{f.file.name}</p>
                  <p className="text-xs text-slate-500">{(f.file.size / 1024).toFixed(0)} KB</p>
                  {f.problem && <p className="text-xs text-red-600">{f.problem}</p>}
                </div>
                <button className="btn-ghost" disabled={busy} onClick={() => removeFile(f.key)}>Remove</button>
              </li>
            ))}
          </ul>
        )}

        {busy && (
          <div>
            <div className="mb-1 flex justify-between text-sm text-slate-600">
              <span>{phase}</span>
              <span>{progress}%</span>
            </div>
            <div className="h-2 overflow-hidden rounded-full bg-slate-100">
              <div className="h-full bg-gradient-to-r from-blue-600 to-purple-600 transition-all" style={{ width: `${progress}%` }} />
            </div>
          </div>
        )}

        <ErrorBox message={error} />

        <button className="btn-primary" disabled={busy || !validCount || !jobId} onClick={analyze}>
          {busy
            ? "Working…"
            : validCount
            ? `Analyze ${validCount} resume${validCount === 1 ? "" : "s"}`
            : "Analyze resumes"}
        </button>
      </div>

      {results && (
        <div className="card mt-6">
          <h2 className="mb-4 text-base font-semibold">Results</h2>
          <table className="w-full">
            <thead className="border-b border-slate-200">
              <tr>
                <th className="th">File</th>
                <th className="th">Result</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {results.map((r, i) => (
                <tr key={i}>
                  <td className="td">{r.filename}</td>
                  <td className="td">
                    {r.status === "ok" ? (
                      <div className="flex flex-wrap items-center gap-4">
                        <ScoreBar value={r.candidate.overall_score} />
                        <Link className="font-medium text-blue-600 hover:underline" to={`/candidates/${r.candidate.id}`}>
                          View profile
                        </Link>
                      </div>
                    ) : (
                      <span className="text-red-600">{r.error}</span>
                    )}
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
