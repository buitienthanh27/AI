
import type { AnalyzeResponse } from '@/lib/types';

const API_BASE = (process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:8000').replace(/\/+$/, '');

export interface SSEEvent {
event: string;
step: number;
ts: number;
data?: Record<string, unknown>;
layer?: number;
name?: string;
status?: string;
text?: string;
message?: string;
result?: AnalyzeResponse;
}

function url(path: string): string {
return API_BASE + path;
}

export async function apiStream(path: string, form: FormData): Promise<ReadableStream<Uint8Array>> {
const res = await fetch(url(path), { method: 'POST', body: form });
if (!res.ok) throw new Error('POST ' + path + ' failed: ' + res.status);
return res.body!;
}

export function parseSSE(buffer: string): SSEEvent[] {
const events: SSEEvent[] = [];
for (const line of buffer.split('\n')) {
if (!line.startsWith('data: ')) continue;
try {
const parsed = JSON.parse(line.slice(6)) as SSEEvent;
events.push(parsed);
} catch { /* skip malformed */ }
}
return events;
}

export const cropdoctorApi = {
health: () => fetch(url('/api/v1/cropdoctor/health')).then(r => r.json()),
demo: () => fetch(url('/api/v1/cropdoctor/demo')).then(r => r.json()),
analyze: (form: FormData) => fetch(url('/api/v1/cropdoctor/analyze'), { method: 'POST', body: form }).then(r => r.json()),
stream: (form: FormData) => apiStream('/api/v1/cropdoctor/analyze/stream', form),
};
