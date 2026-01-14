"use client";

import { useEffect, useState } from "react";

import { apiGet, apiPut } from "@/lib/api";
import type { Order } from "@/lib/types";

export default function OrdersPage() {
  const [orders, setOrders] = useState<Order[]>([]);
  const [filters, setFilters] = useState({
    order_number: "",
    delivery_status: "",
    payment_status: "",
    date_from: "",
    date_to: ""
  });
  const [shippingUpdate, setShippingUpdate] = useState({
    orderId: "",
    tracking_number: "",
    delivery_status: "",
    payment_status: "",
    cod_amount_pkr: "",
    shipping_charges_pkr: "",
    gst_pkr: "",
    deduction_pkr: ""
  });
  const [shippingMessage, setShippingMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function loadOrders() {
    const params = new URLSearchParams();
    Object.entries(filters).forEach(([key, value]) => {
      if (value) params.append(key, value);
    });

    try {
      setError(null);
      const data = await apiGet<Order[]>(`/orders?${params.toString()}`);
      setOrders(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load orders");
    }
  }

  useEffect(() => {
    loadOrders();
  }, []);

  async function submitShippingUpdate() {
    if (!shippingUpdate.orderId) {
      setShippingMessage("Select an order to update.");
      return;
    }
    const payload: Record<string, unknown> = {};
    if (shippingUpdate.tracking_number) payload.tracking_number = shippingUpdate.tracking_number;
    if (shippingUpdate.delivery_status) payload.delivery_status = shippingUpdate.delivery_status;
    if (shippingUpdate.payment_status) payload.payment_status = shippingUpdate.payment_status;
    if (shippingUpdate.cod_amount_pkr) payload.cod_amount_pkr = Number(shippingUpdate.cod_amount_pkr);
    if (shippingUpdate.shipping_charges_pkr)
      payload.shipping_charges_pkr = Number(shippingUpdate.shipping_charges_pkr);
    if (shippingUpdate.gst_pkr) payload.gst_pkr = Number(shippingUpdate.gst_pkr);
    if (shippingUpdate.deduction_pkr) payload.deduction_pkr = Number(shippingUpdate.deduction_pkr);

    try {
      setShippingMessage(null);
      await apiPut(`/orders/${shippingUpdate.orderId}`, payload);
      await loadOrders();
      setShippingMessage("Shipping updated.");
    } catch (err) {
      setShippingMessage(err instanceof Error ? err.message : "Failed to update shipping");
    }
  }

  return (
    <main>
      <h1>Orders</h1>
      <div style={{ display: "grid", gap: "8px", marginBottom: "12px" }}>
        <input
          placeholder="Order #"
          value={filters.order_number}
          onChange={(event) => setFilters({ ...filters, order_number: event.target.value })}
        />
        <input
          placeholder="Delivery Status"
          value={filters.delivery_status}
          onChange={(event) => setFilters({ ...filters, delivery_status: event.target.value })}
        />
        <input
          placeholder="Payment Status"
          value={filters.payment_status}
          onChange={(event) => setFilters({ ...filters, payment_status: event.target.value })}
        />
        <div style={{ display: "flex", gap: "8px" }}>
          <input
            type="date"
            value={filters.date_from}
            onChange={(event) => setFilters({ ...filters, date_from: event.target.value })}
          />
          <input
            type="date"
            value={filters.date_to}
            onChange={(event) => setFilters({ ...filters, date_to: event.target.value })}
          />
        </div>
        <button type="button" onClick={loadOrders}>
          Apply Filters
        </button>
      </div>

      {error ? <p style={{ color: "#b00020" }}>{error}</p> : null}
      <section style={{ marginBottom: "16px" }}>
        <h2>Manual Shipping Update</h2>
        <div style={{ display: "grid", gap: "8px", marginBottom: "8px" }}>
          <select
            value={shippingUpdate.orderId}
            onChange={(event) => setShippingUpdate({ ...shippingUpdate, orderId: event.target.value })}
          >
            <option value="">Select order</option>
            {orders.map((order) => (
              <option key={order.id} value={order.id}>
                {order.order_number}
              </option>
            ))}
          </select>
          <input
            placeholder="Tracking #"
            value={shippingUpdate.tracking_number}
            onChange={(event) =>
              setShippingUpdate({ ...shippingUpdate, tracking_number: event.target.value })
            }
          />
          <input
            placeholder="Delivery Status (Delivered/Return/In Transit)"
            value={shippingUpdate.delivery_status}
            onChange={(event) =>
              setShippingUpdate({ ...shippingUpdate, delivery_status: event.target.value })
            }
          />
          <input
            placeholder="Payment Status (Received/Not Received)"
            value={shippingUpdate.payment_status}
            onChange={(event) =>
              setShippingUpdate({ ...shippingUpdate, payment_status: event.target.value })
            }
          />
          <div style={{ display: "flex", gap: "8px" }}>
            <input
              placeholder="COD Amount"
              value={shippingUpdate.cod_amount_pkr}
              onChange={(event) =>
                setShippingUpdate({ ...shippingUpdate, cod_amount_pkr: event.target.value })
              }
            />
            <input
              placeholder="Shipping Charges"
              value={shippingUpdate.shipping_charges_pkr}
              onChange={(event) =>
                setShippingUpdate({ ...shippingUpdate, shipping_charges_pkr: event.target.value })
              }
            />
          </div>
          <div style={{ display: "flex", gap: "8px" }}>
            <input
              placeholder="GST"
              value={shippingUpdate.gst_pkr}
              onChange={(event) =>
                setShippingUpdate({ ...shippingUpdate, gst_pkr: event.target.value })
              }
            />
            <input
              placeholder="Deduction"
              value={shippingUpdate.deduction_pkr}
              onChange={(event) =>
                setShippingUpdate({ ...shippingUpdate, deduction_pkr: event.target.value })
              }
            />
          </div>
          <button type="button" onClick={submitShippingUpdate}>
            Update Shipping
          </button>
        </div>
        {shippingMessage ? <p>{shippingMessage}</p> : null}
      </section>
      <table style={{ width: "100%", borderCollapse: "collapse" }}>
        <thead>
          <tr>
            <th style={{ textAlign: "left" }}>Order #</th>
            <th style={{ textAlign: "left" }}>Date</th>
            <th style={{ textAlign: "left" }}>Amount</th>
            <th style={{ textAlign: "left" }}>Qty</th>
            <th style={{ textAlign: "left" }}>Customer</th>
            <th style={{ textAlign: "left" }}>City</th>
            <th style={{ textAlign: "left" }}>Delivery</th>
            <th style={{ textAlign: "left" }}>Payment</th>
          </tr>
        </thead>
        <tbody>
          {orders.map((order) => (
            <tr key={order.id}>
              <td>
                {order.order_number}
                {order.is_canceled ? (
                  <span
                    style={{
                      marginLeft: "8px",
                      padding: "2px 6px",
                      borderRadius: "10px",
                      background: "#f8d7da",
                      color: "#7a1b1f",
                      fontSize: "12px"
                    }}
                  >
                    Canceled
                  </span>
                ) : null}
              </td>
              <td>{order.date || ""}</td>
              <td>{order.amount_pkr}</td>
              <td>{order.qty_total}</td>
              <td>{order.customer_name || ""}</td>
              <td>{order.city || ""}</td>
              <td>{order.delivery_status || ""}</td>
              <td>{order.payment_status || ""}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </main>
  );
}
