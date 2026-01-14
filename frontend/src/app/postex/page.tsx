"use client";

import { useEffect, useMemo, useState } from "react";

import { apiGet } from "@/lib/api";
import type { Order, PostexTransaction } from "@/lib/types";

export default function PostExPage() {
  const [transactions, setTransactions] = useState<PostexTransaction[]>([]);
  const [orders, setOrders] = useState<Order[]>([]);
  const [showUnmatched, setShowUnmatched] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function loadData() {
    try {
      setError(null);
      const [postexData, orderData] = await Promise.all([
        apiGet<PostexTransaction[]>("/postex"),
        apiGet<Order[]>("/orders")
      ]);
      setTransactions(postexData);
      setOrders(orderData);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load PostEx data");
    }
  }

  useEffect(() => {
    loadData();
  }, []);

  const orderSet = useMemo(() => new Set(orders.map((o) => o.order_number.replace(/^#/, ""))), [orders]);

  const filtered = useMemo(() => {
    if (!showUnmatched) return transactions;
    return transactions.filter((txn) => !orderSet.has(txn.order_ref_number.replace(/^#/, "")));
  }, [transactions, showUnmatched, orderSet]);

  return (
    <main>
      <h1>PostEx</h1>
      <label style={{ display: "block", marginBottom: "8px" }}>
        <input
          type="checkbox"
          checked={showUnmatched}
          onChange={(event) => setShowUnmatched(event.target.checked)}
        />{" "}
        Show only unmatched
      </label>

      {error ? <p style={{ color: "#b00020" }}>{error}</p> : null}
      <table style={{ width: "100%", borderCollapse: "collapse" }}>
        <thead>
          <tr>
            <th style={{ textAlign: "left" }}>Order Ref</th>
            <th style={{ textAlign: "left" }}>Tracking</th>
            <th style={{ textAlign: "left" }}>Status</th>
            <th style={{ textAlign: "left" }}>COD</th>
            <th style={{ textAlign: "left" }}>Shipping</th>
            <th style={{ textAlign: "left" }}>GST</th>
            <th style={{ textAlign: "left" }}>Deduction</th>
            <th style={{ textAlign: "left" }}>Net</th>
          </tr>
        </thead>
        <tbody>
          {filtered.map((txn) => (
            <tr key={txn.id}>
              <td>{txn.order_ref_number}</td>
              <td>{txn.tracking_number || ""}</td>
              <td>{txn.status_raw || ""}</td>
              <td>{txn.cod_amount_pkr}</td>
              <td>{txn.shipping_charges_pkr}</td>
              <td>{txn.gst_pkr}</td>
              <td>{txn.deduction_pkr}</td>
              <td>{txn.net_amount_pkr}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </main>
  );
}
