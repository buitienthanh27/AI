"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import Image from "next/image";

export function ImageUploader({
  onAnalyze,
  isAnalyzing,
  onPreviewChange,
}: {
  onAnalyze: (file: File, cropType: string, location: string) => void;
  isAnalyzing: boolean;
  onPreviewChange?: (url: string | null) => void;
}) {
  const [preview, setPreview] = useState<string | null>(null);
  const [cropType, setCropType] = useState("tomato");
  const [location, setLocation] = useState("Vietnam");
  const [dragOver, setDragOver] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);
  const [hasFile, setHasFile] = useState(false);

  const handleFile = useCallback((file: File) => {
    if (!file.type.startsWith("image/")) return;
    const url = URL.createObjectURL(file);
    setPreview((p) => { if (p) URL.revokeObjectURL(p); return url; });
  }, []);

  const onSubmit = () => {
    const file = inputRef.current?.files?.[0];
    if (!file) return;
    onAnalyze(file, cropType, location);
  };

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const f = e.target.files?.[0];
    if (!f) return;
    handleFile(f);
    setHasFile(true);
  };

  useEffect(() => {
    return () => {
      if (preview) URL.revokeObjectURL(preview);
    };
  }, [preview]);

  useEffect(() => {
    onPreviewChange?.(preview);
  }, [preview, onPreviewChange]);

  useEffect(() => {
    const el = inputRef.current;
    if (!el) return;
    const handler = () => onAnalyze(el.files![0], cropType, location);
    el.addEventListener("change", handler);
    return () => el.removeEventListener("change", handler);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [cropType, location]);

  return (
    <div className="space-y-4">
      <div
        className={`relative rounded-2xl border-2 border-dashed p-6 transition-colors ${
          dragOver ? "border-[var(--accent-color)] bg-[var(--accent-color)]/5" : "border-zinc-700"
        }`}
        onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
        onDragLeave={() => setDragOver(false)}
        onDrop={(e) => {
          e.preventDefault();
          setDragOver(false);
          const f = e.dataTransfer.files[0];
          if (f) handleFile(f);
          if (inputRef.current) {
            const dt = new DataTransfer();
            dt.items.add(f);
            inputRef.current.files = dt.files;
            setHasFile(true);
          }
        }}
        onClick={() => inputRef.current?.click()}
      >
        <input
          ref={inputRef}
          type="file"
          accept="image/*"
          className="hidden"
          aria-label="Upload image"
          title="Upload image"
          onChange={handleInputChange}
        />

        <AnimatePresence mode="wait">
          {preview ? (
            <motion.div
              key="preview"
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              className="space-y-3"
            >
              <Image
                src={preview}
                alt="preview"
                width={560}
                height={224}
                className="mx-auto max-h-56 rounded-xl object-contain"
              />
              <p className="text-center text-xs text-zinc-500">Nhấn để đổi ảnh khác</p>
            </motion.div>
          ) : (
            <motion.div
              key="placeholder"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="flex flex-col items-center justify-center py-8 text-zinc-500"
            >
              <svg className="mb-2 h-10 w-10" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
              </svg>
              <p className="text-sm">Kéo ảnh vào đây hoặc nhấn để chọn</p>
              <p className="text-xs text-zinc-600 mt-1">JPG, PNG · tối đa 10MB</p>
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      <div className="flex flex-wrap gap-3">
        <select
          aria-label="Loại cây trồng"
          value={cropType}
          onChange={(e) => setCropType(e.target.value)}
          disabled={isAnalyzing}
          className="app-surface rounded-xl bg-transparent px-3 py-2 text-sm text-zinc-200 outline-none disabled:opacity-50"
        >
          <option value="tomato">Cà chua</option>
          <option value="apple">Táo</option>
          <option value="grape">Nho</option>
          <option value="corn">Ngô</option>
          <option value="potato">Khoai tây</option>
          <option value="pepper">Ớt</option>
          <option value="wheat">Lúa</option>
          <option value="other">Khác</option>
        </select>
        <input
          value={location}
          onChange={(e) => setLocation(e.target.value)}
          disabled={isAnalyzing}
          placeholder="Khu vực"
          className="app-surface rounded-xl bg-transparent px-3 py-2 text-sm text-zinc-200 outline-none disabled:opacity-50"
        />
        <button
          type="button"
          onClick={onSubmit}
          disabled={!hasFile || isAnalyzing}
          className="rounded-xl bg-[var(--accent-color)] px-5 py-2 text-sm font-bold text-black transition hover:brightness-110 disabled:opacity-40"
        >
          {isAnalyzing ? "Đang phân tích..." : "Phân tích bệnh"}
        </button>
      </div>
    </div>
  );
}
