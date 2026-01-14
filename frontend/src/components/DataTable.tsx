type DataTableProps = {
  columns: string[];
  rows: Array<Record<string, string | number | null>>;
};

export default function DataTable({ columns, rows }: DataTableProps) {
  return (
    <table style={{ width: "100%", borderCollapse: "collapse" }}>
      <thead>
        <tr>
          {columns.map((col) => (
            <th key={col} style={{ borderBottom: "1px solid #ddd", textAlign: "left", padding: "6px" }}>
              {col}
            </th>
          ))}
        </tr>
      </thead>
      <tbody>
        {rows.map((row, idx) => (
          <tr key={idx}>
            {columns.map((col) => (
              <td key={col} style={{ borderBottom: "1px solid #f0f0f0", padding: "6px" }}>
                {row[col] ?? ""}
              </td>
            ))}
          </tr>
        ))}
      </tbody>
    </table>
  );
}
