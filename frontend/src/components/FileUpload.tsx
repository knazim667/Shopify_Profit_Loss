type FileUploadProps = {
  label: string;
  multiple?: boolean;
  onChange?: (files: FileList | null) => void;
};

export default function FileUpload({ label, multiple, onChange }: FileUploadProps) {
  return (
    <label style={{ display: "block" }}>
      {label}
      <input
        type="file"
        multiple={multiple}
        style={{ display: "block", marginTop: "6px" }}
        onChange={(event) => onChange?.(event.target.files)}
      />
    </label>
  );
}
