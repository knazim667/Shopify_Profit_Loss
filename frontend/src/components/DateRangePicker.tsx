type DateRangePickerProps = {
  from?: string;
  to?: string;
  onChange?: (range: { from: string; to: string }) => void;
};

export default function DateRangePicker({ from = "", to = "", onChange }: DateRangePickerProps) {
  return (
    <div style={{ display: "flex", gap: "8px", alignItems: "center" }}>
      <input
        type="date"
        value={from}
        onChange={(event) => onChange?.({ from: event.target.value, to })}
      />
      <span>to</span>
      <input
        type="date"
        value={to}
        onChange={(event) => onChange?.({ from, to: event.target.value })}
      />
    </div>
  );
}
