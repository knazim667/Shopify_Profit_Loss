"use client";

import { useEffect, useState } from "react";

import { apiGet } from "@/lib/api";
import type { Customer } from "@/lib/types";

export default function CustomersPage() {
  const [customers, setCustomers] = useState<Customer[]>([]);
  const [error, setError] = useState<string | null>(null);

  async function loadCustomers() {
    try {
      setError(null);
      const data = await apiGet<Customer[]>("/customers");
      setCustomers(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load customers");
    }
  }

  useEffect(() => {
    loadCustomers();
  }, []);

  return (
    <main>
      <h1>Customers</h1>
      {error ? <p style={{ color: "#b00020" }}>{error}</p> : null}
      <table style={{ width: "100%", borderCollapse: "collapse" }}>
        <thead>
          <tr>
            <th style={{ textAlign: "left" }}>Name</th>
            <th style={{ textAlign: "left" }}>Email</th>
            <th style={{ textAlign: "left" }}>Phone</th>
          </tr>
        </thead>
        <tbody>
          {customers.map((customer) => (
            <tr key={customer.id}>
              <td>{customer.name}</td>
              <td>{customer.email || ""}</td>
              <td>{customer.phone || ""}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </main>
  );
}
