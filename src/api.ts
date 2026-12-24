
const API_URL = "http://127.0.0.1:8000";

export interface TokenUsage {
  input_tokens?: number | null;
  output_tokens?: number | null;
  total_tokens?: number | null;
}

export interface Vote {
  provider: string;
  verdict: string;
  reason: string;
  self_review?: boolean;
  usage?: TokenUsage;
}

export interface ChatResult {
  success: boolean;
  answer?: string;
  error?: string;
  provider?: string;
  model?: string;
  category?: string;
  usage?: TokenUsage;
  local_execution?: boolean;
  verified?: boolean;
  council_approved?: boolean;
  council_bypassed?: boolean;
  correction_rounds?: number;
  total_latency_ms?: number;
  latency_ms?: number;
  votes?: Vote[];
  council?: {
    decision: string;
    approvals: number;
    rejections: number;
    unavailable: number;
  };
}

export interface Provider {
  id: string;
  name: string;
  model: string;
  configured: boolean;
  statistics?: {
    eligible: boolean;
    score: number;
    daily_budget: number;
    used_tokens: number;
    remaining_budget: number;
    unknown_usage_requests: number;
  } | null;
}

export interface UsageRecord {
  provider: string;
  total_requests: number;
  successful_requests: number;
  failed_requests: number;
  total_tokens: number | null;
  unknown_usage_requests: number;
  average_latency_ms: number | null;
}

async function request<T>(
  path: string,
  options: RequestInit = {}
): Promise<T> {

  const response = await fetch(
    `${API_URL}${path}`,
    options
  );

  if (!response.ok) {
    throw new Error(
      `Backend HTTP error: ${response.status}`
    );
  }

  return response.json() as Promise<T>;
}

export function getHealth() {
  return request<{
    status: string;
    configured_providers: number;
    total_providers: number;
  }>("/health");
}

export function getProviders() {
  return request<Provider[]>("/providers");
}

export function getUsage() {
  return request<UsageRecord[]>("/usage");
}

export function sendMessage(
  message: string,
  language: string,
  assistantName: string
) {
  return request<ChatResult>("/chat", {
    method: "POST",

    headers: {
      "Content-Type": "application/json"
    },

    body: JSON.stringify({
      message,
      language,
      assistant_name: assistantName
    })
  });
}
