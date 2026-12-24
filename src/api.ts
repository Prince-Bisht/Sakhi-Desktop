const API_URL = "/sakhi-api";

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
  tool_executed?: boolean;
  verified?: boolean;
  council_approved?: boolean;
  council_bypassed?: boolean;
  correction_rounds?: number;
  total_latency_ms?: number;
  latency_ms?: number;
  conversation_id?: string;
  execution_mode?: string;
  history_messages_available?: number;
  external_context_enabled?: boolean;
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

export interface Conversation {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
}

export interface SavedMessage {
  id: number;
  role: "user" | "assistant";
  content: string;
  created_at: string;
}

export interface MemoryRecord {
  id: number;
  memory_key: string;
  memory_value: string;
  category: string;
  created_at: string;
  updated_at: string;
}

export interface HealthStatus {
  status: string;
  configured_providers: number;
  total_providers: number;
  memory_ready?: boolean;
  local_tools_ready?: boolean;
  local_model_ready?: boolean;
  computer_tools_ready?: boolean;
  authentication_enabled?: boolean;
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

function jsonRequest(
  method: string,
  data: unknown
): RequestInit {

  return {
    method,
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify(data)
  };
}

export function getHealth() {
  return request<HealthStatus>("/health");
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
  assistantName: string,
  conversationId: string | null = null,
  useExternalContext = false
) {

  return request<ChatResult>(
    "/chat",
    jsonRequest("POST", {
      message,
      language,
      assistant_name: assistantName,
      conversation_id: conversationId,
      use_external_context: useExternalContext
    })
  );
}

export function getConversations() {
  return request<Conversation[]>(
    "/conversations"
  );
}

export function createConversation(
  title = "New conversation"
) {

  return request<{
    success: boolean;
    conversation_id: string;
  }>(
    "/conversations",
    jsonRequest("POST", { title })
  );
}

export function getConversationHistory(
  id: string
) {

  return request<SavedMessage[]>(
    `/conversations/${encodeURIComponent(id)}`
  );
}

export function deleteConversation(
  id: string
) {

  return request<{ success: boolean }>(
    `/conversations/${encodeURIComponent(id)}`,
    { method: "DELETE" }
  );
}

export function getMemories() {
  return request<MemoryRecord[]>("/memories");
}

export function saveMemory(
  key: string,
  value: string,
  category = "general"
) {

  return request<{ success: boolean }>(
    "/memories",
    jsonRequest("POST", {
      key,
      value,
      category
    })
  );
}

export function deleteMemory(key: string) {

  return request<{ success: boolean }>(
    `/memories/${encodeURIComponent(key)}`,
    { method: "DELETE" }
  );
}