import { Fragment, useState, type FormEvent } from "react";

import { api } from "../api/endpoints";
import { ErrorBox } from "../components/Feedback";
import { useLoad } from "../hooks/useLoad";
import { formatDateTime } from "../lib/dates";
import { useWallet } from "./WalletLayout";

// screen 10: upload a bank statement and watch it being processed (doc 1 section 13)
export function ImportPage() {
  const { wallet, version, lastMessage, canMoney } = useWallet();
  const jobs = useLoad(() => api.imports(wallet.id), [wallet.id, version]);
  const [file, setFile] = useState<File | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [open, setOpen] = useState<number | null>(null);

  const upload = async (event: FormEvent) => {
    event.preventDefault();
    if (!file) return;
    // keep the form element now; after the await below, event.currentTarget is no longer set
    const form = event.currentTarget as HTMLFormElement;
    setError(null);
    try {
      await api.uploadStatement(wallet.id, file);
      // clears the file box too, so it matches the state
      form.reset();
      setFile(null);
      jobs.reload();
    } catch (err) {
      setError((err as Error).message);
    }
  };

  // the newest progress message from the wallet's websocket ("row 40 of 120")
  const progress = lastMessage?.type === "import_progress" ? lastMessage : null;

  return (
    <>
      {canMoney && (
        <form className="card" onSubmit={upload}>
          <h2>Import a statement</h2>
          <p className="muted">A .csv or .xlsx file up to 1 MB and 1,000 rows, with columns date, description, amount and (optional) category.
            Each row becomes an expense paid by you and split equally between the owners and members.</p>
          {/* a file input can't be controlled by state; we just read the chosen file (react doc 06 section 6) */}
          <input type="file" accept=".csv,.xlsx" onChange={(e) => setFile(e.target.files?.[0] ?? null)} />
          <button disabled={!file}>Upload</button>
          {progress && (
            <p>Processing row {progress.row} of {progress.total}…</p>
          )}
        </form>
      )}
      <ErrorBox message={jobs.error ?? error} />
      <table>
        <thead><tr><th>When</th><th>File</th><th>Status</th><th className="num">Added</th><th className="num">Skipped</th></tr></thead>
        <tbody>
          {jobs.data?.map((job) => (
            // a Fragment groups the row and its problem rows; it takes the key because it's what map returns (react doc 01 section 5)
            <Fragment key={job.id}>
              <tr onClick={() => setOpen(open === job.id ? null : job.id)} className="clickable">
                <td>{formatDateTime(job.created_at)}</td>
                <td>{job.filename}</td>
                <td>{job.status}</td>
                <td className="num">{job.added}</td>
                <td className="num">{job.skipped}{job.problems.length > 0 && " (show)"}</td>
              </tr>
              {open === job.id && job.problems.map((p) => (
                <tr key={`${job.id}-${p.row}`} className="detail">
                  <td />
                  <td colSpan={4}>{p.row > 0 ? `Row ${p.row}: ` : ""}{p.reason}</td>
                </tr>
              ))}
            </Fragment>
          ))}
        </tbody>
      </table>
    </>
  );
}
