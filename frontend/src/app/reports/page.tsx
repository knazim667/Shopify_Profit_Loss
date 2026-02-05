"use client";

import { useEffect, useState } from "react";

import DateRangePicker from "@/components/DateRangePicker";
import { apiGet } from "@/lib/api";
import type { OrderProfit, PnLResponse, SkuProfit } from "@/lib/types";

export default function ReportsPage() {
  function formatDate(value: Date) {
    const year = value.getFullYear();
    const month = String(value.getMonth() + 1).padStart(2, "0");
    const day = String(value.getDate()).padStart(2, "0");
    return `${year}-${month}-${day}`;
  }

  function defaultRange() {
    const today = new Date();
    const from = new Date(today);
    from.setMonth(from.getMonth() - 3);
    return { from: formatDate(from), to: formatDate(today) };
  }

  const [range, setRange] = useState(defaultRange);
  const [pnl, setPnl] = useState<PnLResponse | null>(null);
  const [orders, setOrders] = useState<OrderProfit[]>([]);
  const [skus, setSkus] = useState<SkuProfit[]>([]);
  const [error, setError] = useState<string | null>(null);

  function formatMoney(value: number) {
    return value.toFixed(2);
  }

  async function loadReports() {
    const params = new URLSearchParams();
    if (range.from) params.append("date_from", range.from);
    if (range.to) params.append("date_to", range.to);

    try {
      setError(null);
      const [pnlData, orderData, skuData] = await Promise.all([
        apiGet<PnLResponse>(`/reports/pnl?${params.toString()}`),
        apiGet<OrderProfit[]>(`/reports/orders-profit?${params.toString()}`),
        apiGet<SkuProfit[]>(`/reports/sku-profit?${params.toString()}`)
      ]);
      setPnl(pnlData);
      setOrders(orderData);
      setSkus(skuData);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load reports");
    }
  }

  useEffect(() => {
    loadReports();
  }, []);

  function exportReport(format: "xlsx" | "pdf") {
    const params = new URLSearchParams();
    if (range.from) params.append("date_from", range.from);
    if (range.to) params.append("date_to", range.to);
    params.append("format", format);
    const baseUrl = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";
    window.open(`${baseUrl}/exports/reports?${params.toString()}`, "_blank");
  }

  return (
    <main>
      <h1>Reports</h1>
      <div style={{ display: "flex", gap: "12px", alignItems: "center", marginBottom: "12px" }}>
        <DateRangePicker
          from={range.from}
          to={range.to}
          onChange={(nextRange) => setRange(nextRange)}
        />
        <button type="button" onClick={loadReports}>
          Run Reports
        </button>
        <button type="button" onClick={() => exportReport("xlsx")}>
          Export Excel
        </button>
        <button type="button" onClick={() => exportReport("pdf")}>
          Export PDF
        </button>
      </div>

      {error ? <p style={{ color: "#b00020" }}>{error}</p> : null}

      {pnl ? (
        <section style={{ marginBottom: "16px" }}>
          <h2>Total P/L</h2>
          <table style={{ width: "100%", borderCollapse: "collapse" }}>
            <tbody>
              <tr>
                <td>Sales (PKR)</td>
                <td>{formatMoney(pnl.sales_pkr)}</td>
              </tr>
              <tr>
                <td>COGS (PKR)</td>
                <td>{formatMoney(pnl.cogs_pkr)}</td>
              </tr>
              <tr>
                <td>Shipping + GST + Deduction (PKR)</td>
                <td>{formatMoney(pnl.shipping_gst_deduction_pkr)}</td>
              </tr>
              <tr>
                <td>Return Loss (PKR)</td>
                <td>{formatMoney(pnl.return_loss_pkr)}</td>
              </tr>
              <tr>
                <td>Expenses Total (PKR)</td>
                <td>{formatMoney(pnl.expenses_total_pkr)}</td>
              </tr>
              <tr>
                <td>Net Profit (PKR)</td>
                <td>{formatMoney(pnl.net_profit_pkr)}</td>
              </tr>
            </tbody>
          </table>
          {Object.keys(pnl.expenses_by_category).length ? (
            <>
              <h3>Expenses by Category</h3>
              <table style={{ width: "100%", borderCollapse: "collapse" }}>
                <thead>
                  <tr>
                    <th style={{ textAlign: "left" }}>Category</th>
                    <th style={{ textAlign: "left" }}>Amount (PKR)</th>
                  </tr>
                </thead>
                <tbody>
                  {Object.entries(pnl.expenses_by_category).map(([category, amount]) => (
                    <tr key={category}>
                      <td>
                        {category}
                        {category === "Ads" && Object.keys(pnl.ads_by_platform || {}).length ? (
                          <details style={{ marginTop: "6px" }}>
                            <summary>View platforms</summary>
                            <div style={{ marginTop: "6px" }}>
                              {Object.entries(pnl.ads_by_platform).map(([platform, value]) => (
                                <div key={platform}>
                                  {platform}: {formatMoney(value)}
                                </div>
                              ))}
                            </div>
                          </details>
                        ) : null}
                      </td>
                      <td>{formatMoney(amount)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </>
          ) : null}
        </section>
      ) : null}

      <section style={{ marginBottom: "16px" }}>
        <h2>Profit per Order</h2>
        <table style={{ width: "100%", borderCollapse: "collapse" }}>
          <thead>
            <tr>
              <th style={{ textAlign: "left" }}>Order #</th>
              <th style={{ textAlign: "left" }}>Date</th>
              <th style={{ textAlign: "left" }}>Amount</th>
              <th style={{ textAlign: "left" }}>COGS</th>
              <th style={{ textAlign: "left" }}>Shipping+GST+Deduction</th>
              <th style={{ textAlign: "left" }}>Return Loss</th>
              <th style={{ textAlign: "left" }}>Net Profit</th>
            </tr>
          </thead>
          <tbody>
            {orders.map((order) => (
              <tr key={order.order_number}>
                <td>{order.order_number}</td>
                <td>{order.date || ""}</td>
                <td>{formatMoney(order.amount_pkr)}</td>
                <td>{formatMoney(order.cogs_pkr)}</td>
                <td>{formatMoney(order.shipping_gst_deduction_pkr)}</td>
                <td>{formatMoney(order.return_loss_pkr)}</td>
                <td>{formatMoney(order.net_profit_pkr)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      <section>
        <h2>Profit per SKU</h2>
        <table style={{ width: "100%", borderCollapse: "collapse" }}>
          <thead>
            <tr>
              <th style={{ textAlign: "left" }}>SKU</th>
              <th style={{ textAlign: "left" }}>Qty</th>
              <th style={{ textAlign: "left" }}>Revenue</th>
              <th style={{ textAlign: "left" }}>COGS</th>
              <th style={{ textAlign: "left" }}>Profit</th>
            </tr>
          </thead>
          <tbody>
            {skus.map((sku) => (
              <tr key={sku.sku}>
                <td>{sku.sku}</td>
                <td>{sku.qty}</td>
                <td>{formatMoney(sku.revenue_pkr)}</td>
                <td>{formatMoney(sku.cogs_pkr)}</td>
                <td>{formatMoney(sku.profit_pkr)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </main>
  );
}
