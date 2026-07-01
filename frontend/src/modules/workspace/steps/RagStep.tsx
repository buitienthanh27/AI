"use client";

import { RagUploadPanel } from "../../customer-config/RagUploadPanel";

interface RagStepProps {
  uploading?: boolean;
  onUpload: (payload: { source_name: string; text: string; file?: File | null }) => Promise<void>;
}

export function RagStep({ uploading, onUpload }: RagStepProps) {
  return <RagUploadPanel uploading={uploading} onUpload={onUpload} />;
}
