"use client";

const CROP_LABELS: Record<string, string> = {
  tomato: "Cà chua",
  apple: "Táo",
  grape: "Nho",
  corn: "Ngô",
  potato: "Khoai tây",
  pepper: "Ớt",
  wheat: "Lúa",
  other: "Khác",
};

interface InputContextCardProps {
  previewUrl: string | null;
  cropType: string;
  location: string;
  analyzing?: boolean;
}

export function InputContextCard({
  previewUrl,
  cropType,
  location,
  analyzing,
}: InputContextCardProps) {
  if (!previewUrl) return null;

  const cropLabel = CROP_LABELS[cropType] ?? cropType;

  return (
    <div className="app-surface-strong rounded-2xl overflow-hidden">
      <div className="flex flex-col sm:flex-row gap-4 p-4">
        {/* Image thumbnail */}
        <div className="flex-shrink-0">
          <div className="relative h-28 w-36 overflow-hidden rounded-xl border border-[var(--app-border)] bg-zinc-900/40">
            <img
              src={previewUrl}
              alt="Ảnh tải lên"
              className="h-full w-full object-cover"
            />
          </div>
        </div>

        {/* Metadata */}
        <div className="flex flex-col justify-center gap-2.5 flex-1 min-w-0">
          <div className="flex flex-wrap items-center gap-x-3 gap-y-1.5">
            <span className="text-[11px] font-semibold uppercase tracking-widest text-zinc-500">
              Cây trồng
            </span>
            <span className="chip-accent">{cropLabel}</span>
          </div>
          <div className="flex flex-wrap items-center gap-x-3 gap-y-1.5">
            <span className="text-[11px] font-semibold uppercase tracking-widest text-zinc-500">
              Vùng
            </span>
            <span className="chip-neutral">{location || "Chưa chọn"}</span>
          </div>
          {!analyzing && (
            <div className="flex flex-wrap items-center gap-x-3 gap-y-1.5">
              <span className="text-[11px] font-semibold uppercase tracking-widest text-zinc-500">
                Đầu vào
              </span>
              <span className="chip-neutral">Ảnh đơn · phân tích bệnh</span>
            </div>
          )}
        </div>

        {/* Analysis progress */}
        {analyzing && (
          <div className="flex-shrink-0 flex items-center gap-3 sm:border-l sm:border-[var(--app-border)] sm:pl-4">
            <div className="flex flex-col items-center gap-1.5">
              <span className="relative flex h-3 w-3">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-[var(--accent-color)] opacity-75" />
                <span className="relative inline-flex rounded-full h-3 w-3 bg-[var(--accent-color)]" />
              </span>
              <span className="text-[11px] font-bold uppercase tracking-wider text-[var(--accent-soft)]">
                Đang xử lý
              </span>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
