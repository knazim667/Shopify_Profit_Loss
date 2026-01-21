from datetime import date
from io import BytesIO

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Spacer, Table, TableStyle, Paragraph
from openpyxl import Workbook

from app.core.db import get_db
from app.crud.customers import list_customers
from app.services.reports import get_pnl_report, get_profit_per_order, get_profit_per_sku

router = APIRouter(prefix="/exports", tags=["exports"])


def _xlsx_response(workbook: Workbook, filename: str) -> StreamingResponse:
    output = BytesIO()
    workbook.save(output)
    output.seek(0)
    headers = {"Content-Disposition": f'attachment; filename="{filename}"'}
    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers=headers,
    )


def _pdf_response(buffer: BytesIO, filename: str) -> StreamingResponse:
    buffer.seek(0)
    headers = {"Content-Disposition": f'attachment; filename="{filename}"'}
    return StreamingResponse(buffer, media_type="application/pdf", headers=headers)


@router.get("/reports")
def export_reports(
    date_from: date | None = None,
    date_to: date | None = None,
    format: str = Query(default="xlsx", pattern="^(xlsx|pdf)$"),
    db: Session = Depends(get_db),
) -> StreamingResponse:
    pnl = get_pnl_report(db, date_from, date_to)
    orders = get_profit_per_order(db, date_from, date_to)
    skus = get_profit_per_sku(db, date_from, date_to)

    if format == "xlsx":
        wb = Workbook()
        ws_pnl = wb.active
        ws_pnl.title = "Total P-L"
        ws_pnl.append(["Metric", "Value"])
        ws_pnl.append(["Sales PKR", pnl.sales_pkr])
        ws_pnl.append(["COGS PKR", pnl.cogs_pkr])
        ws_pnl.append(["Shipping+GST+Deduction PKR", pnl.shipping_gst_deduction_pkr])
        ws_pnl.append(["Return Loss PKR", pnl.return_loss_pkr])
        ws_pnl.append(["Expenses Total PKR", pnl.expenses_total_pkr])
        ws_pnl.append(["Net Profit PKR", pnl.net_profit_pkr])

        ws_orders = wb.create_sheet("Profit per Order")
        ws_orders.append(
            [
                "Order #",
                "Date",
                "Amount PKR",
                "COGS PKR",
                "Shipping+GST+Deduction PKR",
                "Return Loss PKR",
                "Net Profit PKR",
            ]
        )
        for row in orders:
            ws_orders.append(
                [
                    row.order_number,
                    str(row.date or ""),
                    row.amount_pkr,
                    row.cogs_pkr,
                    row.shipping_gst_deduction_pkr,
                    row.return_loss_pkr,
                    row.net_profit_pkr,
                ]
            )

        ws_skus = wb.create_sheet("Profit per SKU")
        ws_skus.append(["SKU", "Qty", "Revenue PKR", "COGS PKR", "Profit PKR"])
        for row in skus:
            ws_skus.append([row.sku, row.qty, row.revenue_pkr, row.cogs_pkr, row.profit_pkr])

        return _xlsx_response(wb, "reports.xlsx")

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    elements: list[object] = []
    elements.append(Paragraph("Reports", styles["Title"]))
    elements.append(Spacer(1, 12))

    pnl_rows = [
        ["Metric", "Value"],
        ["Sales PKR", f"{pnl.sales_pkr:.2f}"],
        ["COGS PKR", f"{pnl.cogs_pkr:.2f}"],
        ["Shipping+GST+Deduction PKR", f"{pnl.shipping_gst_deduction_pkr:.2f}"],
        ["Return Loss PKR", f"{pnl.return_loss_pkr:.2f}"],
        ["Expenses Total PKR", f"{pnl.expenses_total_pkr:.2f}"],
        ["Net Profit PKR", f"{pnl.net_profit_pkr:.2f}"],
    ]
    pnl_table = Table(pnl_rows)
    pnl_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ]
        )
    )
    elements.append(pnl_table)
    elements.append(Spacer(1, 12))

    order_rows = [
        [
            "Order #",
            "Date",
            "Amount",
            "COGS",
            "Shipping+GST+Deduction",
            "Return Loss",
            "Net Profit",
        ]
    ]
    for row in orders:
        order_rows.append(
            [
                row.order_number,
                str(row.date or ""),
                f"{row.amount_pkr:.2f}",
                f"{row.cogs_pkr:.2f}",
                f"{row.shipping_gst_deduction_pkr:.2f}",
                f"{row.return_loss_pkr:.2f}",
                f"{row.net_profit_pkr:.2f}",
            ]
        )
    order_table = Table(order_rows, repeatRows=1)
    order_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ]
        )
    )
    elements.append(Paragraph("Profit per Order", styles["Heading2"]))
    elements.append(order_table)
    elements.append(Spacer(1, 12))

    sku_rows = [["SKU", "Qty", "Revenue", "COGS", "Profit"]]
    for row in skus:
        sku_rows.append(
            [
                row.sku,
                str(row.qty),
                f"{row.revenue_pkr:.2f}",
                f"{row.cogs_pkr:.2f}",
                f"{row.profit_pkr:.2f}",
            ]
        )
    sku_table = Table(sku_rows, repeatRows=1)
    sku_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ]
        )
    )
    elements.append(Paragraph("Profit per SKU", styles["Heading2"]))
    elements.append(sku_table)

    doc.build(elements)
    return _pdf_response(buffer, "reports.pdf")


@router.get("/customers")
def export_customers(
    format: str = Query(default="xlsx", pattern="^(xlsx)$"),
    db: Session = Depends(get_db),
) -> StreamingResponse:
    customers = list_customers(db, limit=100000, offset=0)
    wb = Workbook()
    ws = wb.active
    ws.title = "Customers"
    ws.append(["Name", "Email", "Phone"])
    for customer in customers:
        ws.append([customer.name, customer.email or "", customer.phone or ""])
    return _xlsx_response(wb, "customers.xlsx")
