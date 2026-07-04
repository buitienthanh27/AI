"use client";

import { useEffect, useMemo, useState } from "react";
import { usePathname, useRouter } from "next/navigation";

import { API_BASE_URL } from "../config";
import type {
  BusinessRulesConfig,
  CaseRecord,
  CustomerConfig,
  DomainAssets,
  DomainSummary,
  FormTemplate,
  MockCase,
} from "../types";

export type BackendStatus = "connecting" | "online" | "offline";
export type WorkspaceStep = "domain" | "config" | "rag" | "intake" | "review";

export function useWorkflowWorkspace() {
  const [domains, setDomains] = useState<DomainSummary[]>([]);
  const [selectedDomainId, setSelectedDomainId] = useState("");
  const [formTemplate, setFormTemplate] = useState<FormTemplate | null>(null);
  const [domainAssets, setDomainAssets] = useState<DomainAssets>({});
  const [customerConfig, setCustomerConfig] = useState<CustomerConfig | null>(null);
  const [formValues, setFormValues] = useState<Record<string, unknown>>({});
  const [inputText, setInputText] = useState("");
  const [mockCases, setMockCases] = useState<MockCase[]>([]);
  const [cases, setCases] = useState<CaseRecord[]>([]);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const pathname = usePathname();
  const router = useRouter();
  const step = useMemo(() => {
    const lastSegment = pathname.split("/").pop();
    return (["domain", "config", "rag", "intake", "review"].includes(lastSegment ?? "")
      ? lastSegment
      : "domain") as WorkspaceStep;
  }, [pathname]);

  const navigateToStep = (newStep: WorkspaceStep) => {
    router.push("/" + newStep);
  };
  const [loadingDomains, setLoadingDomains] = useState(true);
  const [loadingDomainConfig, setLoadingDomainConfig] = useState(false);
  const [loadingCase, setLoadingCase] = useState(false);
  const [savingCustomerConfig, setSavingCustomerConfig] = useState(false);
  const [uploadingRag, setUploadingRag] = useState(false);
  const [loadingApproval, setLoadingApproval] = useState(false);
  const [actionMessage, setActionMessage] = useState("");
  const [backendStatus, setBackendStatus] = useState<BackendStatus>("connecting");

  const selectedCase = useMemo(() => cases.find((item) => item.id === selectedId) ?? null, [cases, selectedId]);
  const selectedDomain = useMemo(
    () => domains.find((domain) => domain.domainId === selectedDomainId) ?? null,
    [domains, selectedDomainId],
  );

  const fetchCases = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/requests`);
      if (!response.ok) throw new Error("Cannot load cases.");
      const data = (await response.json()) as CaseRecord[];
      setCases((current) => {
        if (JSON.stringify(current) === JSON.stringify(data)) {
          return current;
        }
        return data;
      });
      setBackendStatus("online");
    } catch {
      setBackendStatus("offline");
    }
  };

  useEffect(() => {
    let active = true;

    async function bootstrap() {
      try {
        const response = await fetch(`${API_BASE_URL}/domains`);
        if (!response.ok) throw new Error("Cannot load domains.");
        const data = (await response.json()) as DomainSummary[];
        if (!active) return;
        setDomains(data);
        setSelectedDomainId(data[0]?.domainId ?? "");
        setBackendStatus("online");
      } catch {
        if (active) setBackendStatus("offline");
      } finally {
        if (active) setLoadingDomains(false);
      }
    }

    bootstrap();
    const initialCasesTimer = window.setTimeout(fetchCases, 0);
    const interval = window.setInterval(fetchCases, 10000);

    return () => {
      active = false;
      window.clearTimeout(initialCasesTimer);
      window.clearInterval(interval);
    };
  }, []);

  useEffect(() => {
    if (!selectedDomainId) return;
    let active = true;

    async function loadDomainConfig() {
      setLoadingDomainConfig(true);

      try {
        const [formResponse, mockResponse, assetsResponse, customerConfigResponse] = await Promise.all([
          fetch(`${API_BASE_URL}/domains/${selectedDomainId}/form-template`),
          fetch(`${API_BASE_URL}/domains/${selectedDomainId}/mock-data`),
          fetch(`${API_BASE_URL}/domains/${selectedDomainId}/assets`),
          fetch(`${API_BASE_URL}/domains/${selectedDomainId}/customer-config`),
        ]);

        if (!formResponse.ok) throw new Error("Cannot load form template.");

        const template = (await formResponse.json()) as FormTemplate;
        const mockData = mockResponse.ok ? ((await mockResponse.json()) as { cases?: MockCase[] }) : { cases: [] };
        const assets = assetsResponse.ok ? ((await assetsResponse.json()) as DomainAssets) : {};
        const config = customerConfigResponse.ok ? ((await customerConfigResponse.json()) as CustomerConfig) : null;

        if (!active) return;
        setFormTemplate(template);
        setDomainAssets(assets);
        setCustomerConfig(config);
        setFormValues({});
        setInputText("");
        setMockCases(mockData.cases ?? []);
        setSelectedId(null);
        setBackendStatus("online");
      } catch {
        if (!active) return;
        setFormTemplate(null);
        setDomainAssets({});
        setCustomerConfig(null);
        setMockCases([]);
        setBackendStatus("offline");
      } finally {
        if (active) setLoadingDomainConfig(false);
      }
    }

    loadDomainConfig();

    return () => {
      active = false;
    };
  }, [selectedDomainId]);

  const submitCase = async () => {
    if (!selectedDomainId || !formTemplate) return;
    setLoadingCase(true);

    try {
      const response = await fetch(`${API_BASE_URL}/intake`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          domain_id: selectedDomainId,
          case_type: formTemplate.caseType,
          text: inputText,
          input_data: formValues,
        }),
      });

      if (!response.ok) throw new Error("Cannot create case.");
      const created = (await response.json()) as CaseRecord;
      setCases((current) => [created, ...current.filter((item) => item.id !== created.id)]);
      setSelectedId(created.id);
      setInputText("");
      setFormValues({});
      router.push("/review");
      setBackendStatus("online");
    } catch {
      setBackendStatus("offline");
    } finally {
      setLoadingCase(false);
    }
  };

  const approveCase = async (decision: "approved" | "rejected") => {
    if (!selectedCase) return;
    setLoadingApproval(true);
    setActionMessage(decision === "approved" ? "Đang phê duyệt case..." : "Đang từ chối case...");

    try {
      const response = await fetch(`${API_BASE_URL}/approve`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          request_id: selectedCase.id,
          decision,
          updated_data: selectedCase.extracted_data,
        }),
      });

      if (!response.ok) return;
      const updated = (await response.json()) as CaseRecord;
      setCases((current) => current.map((item) => (item.id === updated.id ? updated : item)));
    } finally {
      setLoadingApproval(false);
      setActionMessage("");
    }
  };

  const saveCustomerConfig = async (payload: {
    system_prompt: string;
    business_rules: BusinessRulesConfig;
    notes: string;
  }) => {
    if (!selectedDomainId) return;
    setSavingCustomerConfig(true);

    try {
      const response = await fetch(`${API_BASE_URL}/domains/${selectedDomainId}/customer-config`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });

      if (!response.ok) throw new Error("Cannot save customer config.");
      const updated = (await response.json()) as CustomerConfig;
      setCustomerConfig(updated);
      setBackendStatus("online");
    } catch {
      setBackendStatus("offline");
      throw new Error("Cannot save customer config.");
    } finally {
      setSavingCustomerConfig(false);
    }
  };

  const uploadRagDocument = async (payload: { source_name: string; text: string; file?: File | null }) => {
    if (!selectedDomainId) return;
    setUploadingRag(true);

    try {
      const body = new FormData();
      body.append("domain_id", selectedDomainId);
      body.append("source_name", payload.source_name);
      body.append("text", payload.text);
      if (payload.file) {
        body.append("file", payload.file);
      }

      const response = await fetch(`${API_BASE_URL}/knowledge-base/upload`, {
        method: "POST",
        body,
      });

      if (!response.ok) throw new Error("Cannot upload RAG document.");
      setBackendStatus("online");
    } catch {
      setBackendStatus("offline");
      throw new Error("Cannot upload RAG document.");
    } finally {
      setUploadingRag(false);
    }
  };

  return {
    domains,
    selectedDomainId,
    selectedDomain,
    setSelectedDomainId,
    formTemplate,
    domainAssets,
    customerConfig,
    formValues,
    setFormValues,
    inputText,
    setInputText,
    mockCases,
    cases,
    selectedId,
    setSelectedId,
    selectedCase,
    step,
    navigateToStep,
    loadingDomains,
    loadingDomainConfig,
    loadingCase,
    savingCustomerConfig,
    uploadingRag,
    loadingApproval,
    actionMessage,
    backendStatus,
    submitCase,
    approveCase,
    saveCustomerConfig,
    uploadRagDocument,
  };
}
