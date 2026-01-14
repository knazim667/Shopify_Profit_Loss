import type { ReactNode } from "react";
import "./globals.css";

export const metadata = {
  title: "P/L MVP",
  description: "Profit/Loss MVP for Shopify Pakistan"
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body className="app">
        <div className="shell">
          <header className="topbar">
            <div className="brand">Rung Riwaaj P/L</div>
            <nav className="nav">
              <a href="/">Dashboard</a>
              <a href="/upload">Upload</a>
              <a href="/products">Products</a>
              <a href="/orders">Orders</a>
              <a href="/customers">Customers</a>
              <a href="/postex">PostEx</a>
              <a href="/expenses">Expenses</a>
              <a href="/reports">Reports</a>
            </nav>
          </header>
          {children}
        </div>
      </body>
    </html>
  );
}
