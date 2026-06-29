import { ImageIcon } from "lucide-react";

interface ImagePlaceholderProps {
  label?: string;
  sublabel?: string;
  className?: string;
  style?: React.CSSProperties;
}

export default function ImagePlaceholder({
  label = "Drop image",
  sublabel = "or browse files",
  className = "",
  style,
}: ImagePlaceholderProps) {
  return (
    <div
      className={`flex flex-col items-center justify-center gap-2 rounded-xl ${className}`}
      style={{
        background: "var(--slate-75)",
        border: "1px dashed var(--color-border-strong)",
        ...style,
      }}
    >
      <ImageIcon
        size={28}
        style={{ color: "var(--text-muted)" }}
        strokeWidth={1.5}
      />
      <div className="text-center">
        <p
          className="text-sm font-medium"
          style={{ color: "var(--text-tertiary)" }}
        >
          {label}
        </p>
        {sublabel && (
          <p className="text-xs" style={{ color: "var(--text-muted)" }}>
            {sublabel}
          </p>
        )}
      </div>
    </div>
  );
}
