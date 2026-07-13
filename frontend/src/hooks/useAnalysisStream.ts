'use client';
import { useState, useRef, useCallback } from 'react';
import type { SSEEvent } from '@/lib/stream';

export interface StreamState {
fullText: string;
currentToken: string;
parsed: Record<string, unknown> | null;
steps: StreamStep[];
isDone: boolean;
error: string | null;
phase: string;
}

export interface StreamStep {
layer: number;
name: string;
status: string;
message: string;
latency_ms: number;
}

export interface UseAnalysisStreamResult {
state: StreamState;
start: (form: FormData) => void;
reset: () => void;
}

export function useAnalysisStream(): UseAnalysisStreamResult {
const [fullText, setFullText] = useState('');
const [currentToken, setCurrentToken] = useState('');
const [parsed, setParsed] = useState<Record<string, unknown> | null>(null);
const [steps, setSteps] = useState<StreamStep[]>([]);
const [isDone, setIsDone] = useState(false);
const [error, setError] = useState<string | null>(null);
const [phase, setPhase] = useState('');
const abortRef = useRef<AbortController | null>(null);

const reset = useCallback(() => {
setFullText('');
setCurrentToken('');
setParsed(null);
setSteps([]);
setIsDone(false);
setError(null);
setPhase('');
abortRef.current?.abort();
}, []);

const start = useCallback((form: FormData) => {
reset();
const controller = new AbortController();
abortRef.current = controller;

fetch('http://localhost:8000/api/v1/cropdoctor/analyze/stream', {
method: 'POST',
body: form,
signal: controller.signal,
}).then(async (res) => {
if (!res.ok) throw new Error('Stream failed: ' + res.status);
const reader = res.body?.getReader();
if (!reader) throw new Error('No reader');
const decoder = new TextDecoder();
let buf = '';
while (true) {
const { done, value } = await reader.read();
if (done) break;
buf += decoder.decode(value, { stream: true });
const lines = buf.split('\n');
buf = lines.pop() || '';
for (const raw of lines) {
if (!raw.startsWith('data: ')) continue;
let evt: SSEEvent;
try { evt = JSON.parse(raw.slice(6)) as SSEEvent; } catch { continue; }
if (evt.event === 'step_update' && evt.data) {
const d = evt.data as Record<string, unknown>;
setSteps((prev) => {
const existing = prev.find((s) => s.layer === d.layer);
if (existing) return prev.map((s) => s.layer === d.layer ? { ...s, ...d } as StreamStep : s);
return [...prev, d as unknown as StreamStep];
});
}
if (evt.event === 'layer_start') {
setPhase((evt.name || '') + '...');
}
if (evt.event === 'token' && typeof evt.text === 'string') {
setCurrentToken(evt.text);
setFullText((prev) => prev + evt.text);
}
if (evt.event === 'final') {
setIsDone(true);
setPhase('');
try {
const parsedObj = JSON.parse(fullText + currentToken);
setParsed(parsedObj);
} catch { /* ignore parse */ }
}
if (evt.event === 'error') {
setError(evt.message || 'Unknown error');
setIsDone(true);
}
}
}
}).catch((err) => {
if ((err as Error).name !== 'AbortError') {
setError((err as Error).message);
setIsDone(true);
}
});
}, [reset]);

return { state: { fullText, currentToken, parsed, steps, isDone, error, phase }, start, reset };
}
