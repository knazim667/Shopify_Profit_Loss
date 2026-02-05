export type Product = {
  sku: string;
  title: string;
  variant: string;
  qty_on_hand: number;
  cogs_pkr: number;
  id: number;
};

export type Customer = {
  id: number;
  name: string;
  email?: string | null;
  phone?: string | null;
};

export type OrderItem = {
  id: number;
  order_id: number;
  sku?: string | null;
  title?: string | null;
  variant?: string | null;
  quantity: number;
  line_total_pkr: number;
};

export type Order = {
  id: number;
  date?: string | null;
  order_number: string;
  amount_pkr: number;
  qty_total: number;
  customer_id?: number | null;
  customer_name?: string | null;
  city?: string | null;
  tracking_number?: string | null;
  delivery_status?: string | null;
  payment_status?: string | null;
  financial_status?: string | null;
  is_canceled: boolean;
  cod_amount_pkr: number;
  shipping_charges_pkr: number;
  gst_pkr: number;
  deduction_pkr: number;
  return_loss_pkr: number;
  stock_decremented: boolean;
  stock_returned: boolean;
  items: OrderItem[];
};

export type PostexTransaction = {
  id: number;
  order_ref_number: string;
  tracking_number?: string | null;
  status_raw?: string | null;
  cod_amount_pkr: number;
  shipping_charges_pkr: number;
  gst_pkr: number;
  deduction_pkr: number;
  net_amount_pkr: number;
  txn_date?: string | null;
};

export type Expense = {
  id: number;
  date?: string | null;
  category: string;
  amount_pkr: number;
  invoice_amount_pkr?: number | null;
  bank_amount_pkr?: number | null;
  adjustment_pkr?: number | null;
  note?: string | null;
  platform?: string | null;
  reference_id?: string | null;
  fx_rate?: number | null;
  amount_usd?: number | null;
};

export type ImportResult = {
  inserted: number;
  updated: number;
  skipped: number;
  warnings: string[];
  unmatched: string[];
};

export type ImportLog = {
  id: number;
  source: string;
  filename?: string | null;
  success: boolean;
  warnings?: string | null;
  imported_at?: string | null;
};

export type PnLResponse = {
  from_date?: string | null;
  to_date?: string | null;
  sales_pkr: number;
  cogs_pkr: number;
  shipping_gst_deduction_pkr: number;
  return_loss_pkr: number;
  expenses_total_pkr: number;
  expenses_by_category: Record<string, number>;
  ads_by_platform: Record<string, number>;
  net_profit_pkr: number;
};

export type OrderProfit = {
  order_number: string;
  date?: string | null;
  amount_pkr: number;
  cogs_pkr: number;
  shipping_gst_deduction_pkr: number;
  return_loss_pkr: number;
  net_profit_pkr: number;
};

export type SkuProfit = {
  sku: string;
  qty: number;
  revenue_pkr: number;
  cogs_pkr: number;
  profit_pkr: number;
};
