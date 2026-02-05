"use client";

import { useEffect, useState } from "react";

import { apiDelete, apiGet, apiPostFile, apiPostFiles, apiPostJson, apiPut } from "@/lib/api";
import type { Expense, ImportResult } from "@/lib/types";

const CATEGORY_OPTIONS = ["General", "Ads", "Shipping", "Content Creator"];

export default function ExpensesPage() {
  const [expenses, setExpenses] = useState<Expense[]>([]);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [form, setForm] = useState({
    date: "",
    category: "General",
    amount_pkr: "",
    note: "",
    platform: "",
    fx_rate: "",
    amount_usd: ""
  });
  const [file, setFile] = useState<File | null>(null);
  const [facebookFiles, setFacebookFiles] = useState<File[]>([]);
  const [importResult, setImportResult] = useState<ImportResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function loadExpenses() {
    try {
      setError(null);
      const data = await apiGet<Expense[]>("/expenses");
      setExpenses(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load expenses");
    }
  }

  useEffect(() => {
    loadExpenses();
  }, []);

  async function submitExpense() {
    try {
      setError(null);
      const payload = {
        date: form.date || null,
        category: form.category,
        amount_pkr: form.amount_pkr ? Number(form.amount_pkr) : 0,
        note: form.note || null,
        platform: form.platform || null,
        fx_rate: form.fx_rate ? Number(form.fx_rate) : null,
        amount_usd: form.amount_usd ? Number(form.amount_usd) : null
      };
      if (editingId) {
        await apiPut<Expense>(`/expenses/${editingId}`, payload);
      } else {
        await apiPostJson<Expense>("/expenses", payload);
      }
      setForm({
        date: "",
        category: "General",
        amount_pkr: "",
        note: "",
        platform: "",
        fx_rate: "",
        amount_usd: ""
      });
      setEditingId(null);
      await loadExpenses();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to save expense");
    }
  }

  async function importTikTok() {
    if (!file) {
      setError("Select a TikTok invoice file.");
      return;
    }
    try {
      setError(null);
      const result = await apiPostFile<ImportResult>("/imports/tiktok-invoice", file);
      setImportResult(result);
      await loadExpenses();
    } catch (err) {
      setError(err instanceof Error ? err.message : "TikTok import failed");
    }
  }

  async function importFacebookReconcile() {
    if (!facebookFiles.length) {
      setError("Select a statement PDF and invoice PDFs.");
      return;
    }
    try {
      setError(null);
      const result = await apiPostFiles<ImportResult>("/imports/facebook-reconcile", facebookFiles);
      setImportResult(result);
      await loadExpenses();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Facebook reconcile failed");
    }
  }

  function startEdit(expense: Expense) {
    setEditingId(expense.id);
    setForm({
      date: expense.date || "",
      category: expense.category,
      amount_pkr: expense.amount_pkr ? String(expense.amount_pkr) : "",
      note: expense.note || "",
      platform: expense.platform || "",
      fx_rate: expense.fx_rate ? String(expense.fx_rate) : "",
      amount_usd: expense.amount_usd ? String(expense.amount_usd) : ""
    });
  }

  async function removeExpense(id: number) {
    try {
      setError(null);
      await apiDelete(`/expenses/${id}`);
      await loadExpenses();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to delete expense");
    }
  }

  return (
    <main>
      <h1>Expenses</h1>

      <section style={{ marginBottom: "16px" }}>
        <h2>{editingId ? "Edit Expense" : "Add Expense"}</h2>
        <div style={{ display: "grid", gap: "8px", maxWidth: "420px" }}>
          <input
            type="date"
            value={form.date}
            onChange={(event) => setForm({ ...form, date: event.target.value })}
          />
          <select
            value={form.category}
            onChange={(event) => setForm({ ...form, category: event.target.value })}
          >
            {CATEGORY_OPTIONS.map((category) => (
              <option key={category} value={category}>
                {category}
              </option>
            ))}
          </select>
          <input
            placeholder="Amount PKR"
            value={form.amount_pkr}
            onChange={(event) => setForm({ ...form, amount_pkr: event.target.value })}
          />
          <input
            placeholder="Note"
            value={form.note}
            onChange={(event) => setForm({ ...form, note: event.target.value })}
          />
          <input
            placeholder="Platform (TikTok/Facebook/Other)"
            value={form.platform}
            onChange={(event) => setForm({ ...form, platform: event.target.value })}
          />
          <input
            placeholder="FX Rate"
            value={form.fx_rate}
            onChange={(event) => setForm({ ...form, fx_rate: event.target.value })}
          />
          <input
            placeholder="Amount USD"
            value={form.amount_usd}
            onChange={(event) => setForm({ ...form, amount_usd: event.target.value })}
          />
          <button type="button" onClick={submitExpense}>
            {editingId ? "Save Changes" : "Add Expense"}
          </button>
          {editingId ? (
            <button
              type="button"
              onClick={() => {
                setEditingId(null);
                setForm({
                  date: "",
                  category: "General",
                  amount_pkr: "",
                  note: "",
                  platform: "",
                  fx_rate: "",
                  amount_usd: ""
                });
              }}
            >
              Cancel Edit
            </button>
          ) : null}
        </div>
      </section>

      <section style={{ marginBottom: "16px" }}>
        <h2>Import TikTok Invoice</h2>
        <input
          type="file"
          onChange={(event) => setFile(event.target.files?.[0] ?? null)}
        />
        <button type="button" onClick={importTikTok} style={{ marginLeft: "8px" }}>
          Import
        </button>
        {importResult ? <pre>{JSON.stringify(importResult, null, 2)}</pre> : null}
      </section>

      <section style={{ marginBottom: "16px" }}>
        <h2>Import Facebook PDF Reconcile</h2>
        <p style={{ marginTop: 0, color: "#555" }}>
          Upload 1 bank statement PDF + all Facebook invoice PDFs together.
        </p>
        <input
          type="file"
          multiple
          onChange={(event) =>
            setFacebookFiles(event.target.files ? Array.from(event.target.files) : [])
          }
        />
        <button
          type="button"
          onClick={importFacebookReconcile}
          style={{ marginLeft: "8px" }}
        >
          Import
        </button>
        {importResult ? <pre>{JSON.stringify(importResult, null, 2)}</pre> : null}
      </section>

      {error ? <p style={{ color: "#b00020" }}>{error}</p> : null}
      <table style={{ width: "100%", borderCollapse: "collapse" }}>
        <thead>
          <tr>
            <th style={{ textAlign: "left" }}>Date</th>
            <th style={{ textAlign: "left" }}>Category</th>
            <th style={{ textAlign: "left" }}>Amount PKR</th>
            <th style={{ textAlign: "left" }}>Invoice PKR</th>
            <th style={{ textAlign: "left" }}>Bank PKR</th>
            <th style={{ textAlign: "left" }}>Adjustment</th>
            <th style={{ textAlign: "left" }}>Reference</th>
            <th style={{ textAlign: "left" }}>Amount USD</th>
            <th style={{ textAlign: "left" }}>FX Rate</th>
            <th style={{ textAlign: "left" }}>Platform</th>
            <th style={{ textAlign: "left" }}>Note</th>
            <th style={{ textAlign: "left" }}>Action</th>
          </tr>
        </thead>
        <tbody>
          {expenses.map((expense) => (
            <tr key={expense.id}>
              <td>{expense.date || ""}</td>
              <td>{expense.category}</td>
              <td>{expense.amount_pkr}</td>
              <td>{expense.invoice_amount_pkr ?? ""}</td>
              <td>{expense.bank_amount_pkr ?? ""}</td>
              <td>{expense.adjustment_pkr ?? ""}</td>
              <td>{expense.reference_id ?? ""}</td>
              <td>{expense.amount_usd ?? ""}</td>
              <td>{expense.fx_rate ?? ""}</td>
              <td>{expense.platform || ""}</td>
              <td>{expense.note || ""}</td>
              <td>
                <button type="button" onClick={() => startEdit(expense)}>
                  Edit
                </button>
                <button
                  type="button"
                  onClick={() => removeExpense(expense.id)}
                  style={{ marginLeft: "8px" }}
                >
                  Delete
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </main>
  );
}
