export interface Metric {
  domain: string;
  avg_faithfulness: number;
  avg_relevance: number;
  avg_latency: number;
  total_evaluations: number;
}
