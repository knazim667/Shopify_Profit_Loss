"use client";

import { useEffect, useState } from "react";

import { apiGet, apiPut } from "@/lib/api";
import type { Product } from "@/lib/types";

export default function ProductsPage() {
  const [products, setProducts] = useState<Product[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [savingId, setSavingId] = useState<number | null>(null);

  async function loadProducts() {
    try {
      setError(null);
      const data = await apiGet<Product[]>("/products");
      setProducts(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load products");
    }
  }

  useEffect(() => {
    loadProducts();
  }, []);

  function updateLocal(id: number, key: keyof Product, value: string) {
    setProducts((prev) =>
      prev.map((item) =>
        item.id === id
          ? { ...item, [key]: key === "qty_on_hand" || key === "cogs_pkr" ? Number(value) : value }
          : item
      )
    );
  }

  async function saveProduct(product: Product) {
    setSavingId(product.id);
    try {
      await apiPut<Product>(`/products/${product.id}`,
        {
          title: product.title,
          variant: product.variant,
          qty_on_hand: product.qty_on_hand,
          cogs_pkr: product.cogs_pkr
        }
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to save product");
    } finally {
      setSavingId(null);
    }
  }

  return (
    <main>
      <h1>Products</h1>
      {error ? <p style={{ color: "#b00020" }}>{error}</p> : null}
      <table style={{ width: "100%", borderCollapse: "collapse" }}>
        <thead>
          <tr>
            <th style={{ textAlign: "left" }}>SKU</th>
            <th style={{ textAlign: "left" }}>Title</th>
            <th style={{ textAlign: "left" }}>Variant</th>
            <th style={{ textAlign: "left" }}>Qty</th>
            <th style={{ textAlign: "left" }}>COGS PKR</th>
            <th style={{ textAlign: "left" }}>Action</th>
          </tr>
        </thead>
        <tbody>
          {products.map((product) => (
            <tr key={product.id}>
              <td>{product.sku}</td>
              <td>{product.title}</td>
              <td>{product.variant}</td>
              <td>
                <input
                  type="number"
                  value={product.qty_on_hand}
                  onChange={(event) => updateLocal(product.id, "qty_on_hand", event.target.value)}
                />
              </td>
              <td>
                <input
                  type="number"
                  value={product.cogs_pkr}
                  onChange={(event) => updateLocal(product.id, "cogs_pkr", event.target.value)}
                />
              </td>
              <td>
                <button
                  type="button"
                  onClick={() => saveProduct(product)}
                  disabled={savingId === product.id}
                >
                  {savingId === product.id ? "Saving..." : "Save"}
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </main>
  );
}
