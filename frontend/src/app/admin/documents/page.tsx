"use client";

import React, { useState } from "react";

export default function DocumentManagementPage() {
  const [domain, setDomain] = useState("agriculture");
  const [tenantId, setTenantId] = useState("default");
  const [file, setFile] = useState<File | null>(null);
  const [status, setStatus] = useState<{ type: "idle" | "loading" | "success" | "error"; message: string }>({ type: "idle", message: "" });

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files.length > 0) {
      setFile(e.target.files[0]);
    }
  };

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) return;

    setStatus({ type: "loading", message: "Uploading..." });
    const formData = new FormData();
    formData.append("file", file);
    formData.append("domain", domain);
    formData.append("tenant_id", tenantId);

    try {
      const res = await fetch("http://localhost:8000/api/rag/ingest/file", {
        method: "POST",
        headers: {
          "X-API-Key": "my-secret-key-123" // Temporary hardcode for admin demo
        },
        body: formData
      });

      const data = await res.json();
      if (res.ok) {
        setStatus({ type: "success", message: `Upload successful! Document ID: ${data.document_id}, Chunks: ${data.chunks_count}` });
        setFile(null);
      } else {
        setStatus({ type: "error", message: data.detail || "Upload failed" });
      }
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : "Network error";
      setStatus({ type: "error", message });
    }
  };

  return (
    <div className="max-w-4xl mx-auto">
      <h1 className="text-2xl font-bold mb-6 text-gray-800">Document Management</h1>
      
      <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200 mb-8">
        <h2 className="text-lg font-semibold text-gray-800 mb-4">Upload New Document</h2>
        
        <form onSubmit={handleUpload} className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label htmlFor="domain" className="block text-sm font-medium text-gray-700 mb-1">Domain</label>
              <select 
                id="domain"
                value={domain}
                onChange={e => setDomain(e.target.value)}
                className="w-full border border-gray-300 rounded px-3 py-2 text-gray-900 focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                <option value="agriculture">Agriculture</option>
                <option value="healthcare">Healthcare</option>
              </select>
            </div>
            <div>
              <label htmlFor="tenantId" className="block text-sm font-medium text-gray-700 mb-1">Tenant ID</label>
              <input 
                id="tenantId"
                type="text" 
                value={tenantId}
                onChange={e => setTenantId(e.target.value)}
                className="w-full border border-gray-300 rounded px-3 py-2 text-gray-900 focus:outline-none focus:ring-2 focus:ring-blue-500"
                placeholder="default"
              />
            </div>
          </div>
          
          <div>
            <label htmlFor="documentFile" className="block text-sm font-medium text-gray-700 mb-1">File (.txt, .pdf)</label>
            <input 
              id="documentFile"
              type="file" 
              accept=".txt,.pdf"
              onChange={handleFileChange}
              className="w-full border border-gray-300 rounded px-3 py-2 text-gray-900 focus:outline-none focus:ring-2 focus:ring-blue-500"
              title="Select a document file"
            />
          </div>

          <button 
            type="submit" 
            disabled={!file || status.type === "loading"}
            className="bg-blue-600 text-white px-4 py-2 rounded font-medium hover:bg-blue-700 transition disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {status.type === "loading" ? "Uploading..." : "Upload Document"}
          </button>
        </form>

        {status.message && (
          <div className={`mt-4 p-4 rounded ${status.type === 'success' ? 'bg-green-50 text-green-800' : 'bg-red-50 text-red-800'}`}>
            {status.message}
          </div>
        )}
      </div>

      <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
        <h2 className="text-lg font-semibold text-gray-800 mb-4">Recent Documents (Placeholder)</h2>
        <div className="text-gray-500 italic text-sm">
          A list of documents will appear here once connected to the metadata store.
        </div>
      </div>
    </div>
  );
}
