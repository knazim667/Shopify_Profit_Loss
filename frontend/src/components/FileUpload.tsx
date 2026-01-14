type FileUploadProps = {
  label: string;
  onChange?: (file: File | null) => void;
};

export default function FileUpload({ label, onChange }: FileUploadProps) {
  return (
    <label style={{ display: "block" }}>
      {label}
      <input
        type="file"
        style={{ display: "block", marginTop: "6px" }}
        onChange={(event) => onChange?.(event.target.files?.[0] ?? null)}
      />
    </label>
  );
}
