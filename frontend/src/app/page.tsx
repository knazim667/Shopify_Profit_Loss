export default function HomePage() {
  return (
    <main>
      <h1>P/L MVP</h1>
      <p>Use the sections below to move from raw data to profit reporting.</p>
      <div style={{ display: "grid", gap: "12px", marginTop: "16px" }}>
        <section>
          <h2>Upload Center</h2>
          <p>Import Shopify products, orders, PostEx CPR, TikTok invoices, or Facebook billing.</p>
        </section>
        <section>
          <h2>Products</h2>
          <p>Maintain SKU, stock on hand, and COGS used in profit calculations.</p>
        </section>
        <section>
          <h2>Orders</h2>
          <p>View order totals, delivery/payment status, and update shipping manually if needed.</p>
        </section>
        <section>
          <h2>Customers</h2>
          <p>Auto-created from orders; review name, email, and phone records.</p>
        </section>
        <section>
          <h2>PostEx</h2>
          <p>COD transactions update delivery status, payment status, and return losses.</p>
        </section>
        <section>
          <h2>Expenses</h2>
          <p>Add or import marketing and operational costs (USD auto-converts to PKR).</p>
        </section>
        <section>
          <h2>Reports</h2>
          <p>View P/L, profit per order, and profit per SKU for delivered/returned orders only.</p>
        </section>
      </div>
    </main>
  );
}
