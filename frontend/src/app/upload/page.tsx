"use client";

import { useEffect, useState } from "react";

import FileUpload from "@/components/FileUpload";
import { apiGet, apiPostFile } from "@/lib/api";
import type { ImportLog, ImportResult } from "@/lib/types";

const SOURCES = [
  { label: "Shopify Products CSV", value: "/imports/shopify-products" },
  { label: "Shopify Orders CSV", value: "/imports/shopify-orders" },
  { label: "PostEx CPR CSV", value: "/imports/postex-cpr" },
  { label: "TikTok Invoice XLSX", value: "/imports/tiktok-invoice" },
  { label: "Facebook Billing CSV", value: "/imports/facebook-billing" }
];

export default function UploadPage() {
  const [source, setSource] = useState(SOURCES[0].value);
  const [file, setFile] = useState<File | null>(null);
  const [result, setResult] = useState<ImportResult | null>(null);
  const [logs, setLogs] = useState<ImportLog[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [loadingLogs, setLoadingLogs] = useState(false);

  async function loadLogs() {
    setLoadingLogs(true);
    try {
      const data = await apiGet<ImportLog[]>("/imports");
      setLogs(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load import logs");
    } finally {
      setLoadingLogs(false);
    }
  }

  useEffect(() => {
    loadLogs();
  }, []);

  async function handleUpload() {
    if (!file) {
      setError("Select a file first.");
      return;
    }
    setError(null);
    setLoading(true);
    try {
      const response = await apiPostFile<ImportResult>(source, file);
      setResult(response);
      await loadLogs();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main>
      <h1>Upload Center</h1>
      <div style={{ display: "grid", gap: "12px", maxWidth: "420px" }}>
        <label>
          Source
          <select
            value={source}
            onChange={(event) => setSource(event.target.value)}
            style={{ display: "block", marginTop: "6px" }}
          >
            {SOURCES.map((item) => (
              <option key={item.value} value={item.value}>
                {item.label}
              </option>
            ))}
          </select>
        </label>

        <FileUpload label="File" onChange={setFile} />

        <button type="button" onClick={handleUpload} disabled={loading}>
          {loading ? "Uploading..." : "Upload"}
        </button>

        {error ? <p style={{ color: "#b00020" }}>{error}</p> : null}
      </div>

      {result ? (
        <section style={{ marginTop: "16px" }}>
          <h2>Result</h2>
          <p>
            Inserted: {result.inserted} | Updated: {result.updated} | Skipped: {result.skipped}
          </p>
          {result.warnings.length ? (
            <>
              <h3>Warnings</h3>
              <ul>
                {result.warnings.map((warning, index) => (
                  <li key={`${warning}-${index}`}>{warning}</li>
                ))}
              </ul>
            </>
          ) : null}
          {result.unmatched.length ? (
            <>
              <h3>Unmatched Orders</h3>
              <ul>
                {result.unmatched.map((orderRef) => (
                  <li key={orderRef}>{orderRef}</li>
                ))}
              </ul>
            </>
          ) : null}
        </section>
      ) : null}

      <section style={{ marginTop: "16px" }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <h2>Import Logs</h2>
          <button type="button" onClick={loadLogs} disabled={loadingLogs}>
            {loadingLogs ? "Refreshing..." : "Refresh"}
          </button>
        </div>
        <table style={{ width: "100%", borderCollapse: "collapse" }}>
          <thead>
            <tr>
              <th style={{ textAlign: "left" }}>ID</th>
              <th style={{ textAlign: "left" }}>Source</th>
              <th style={{ textAlign: "left" }}>Filename</th>
              <th style={{ textAlign: "left" }}>Success</th>
              <th style={{ textAlign: "left" }}>Warnings</th>
              <th style={{ textAlign: "left" }}>Imported At</th>
            </tr>
          </thead>
          <tbody>
            {logs.map((log) => (
              <tr key={log.id}>
                <td>{log.id}</td>
                <td>{log.source}</td>
                <td>{log.filename || ""}</td>
                <td>{log.success ? "Yes" : "No"}</td>
                <td>{log.warnings || ""}</td>
                <td>{log.imported_at || ""}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </main>
  );
}
