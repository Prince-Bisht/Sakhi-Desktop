
import { useEffect, useRef, useState } from "react";

import MessageRenderer from "./MessageRenderer";

import {
  getHealth,
  getProviders,
  getUsage,
  sendMessage,
  getConversations,
  getConversationHistory,
  deleteConversation,
  getMemories,
  saveMemory,
  deleteMemory
} from "./api";

import type {
  ChatResult,
  Provider,
  UsageRecord,
  Conversation,
  SavedMessage,
  MemoryRecord
} from "./api";

import "./App.css";

type Page =
  | "Assistant"
  | "AI Council"
  | "AI Credits"
  | "Learning"
  | "Memory"
  | "Cloud Sync"
  | "Resources"
  | "Settings";

const navigation: Page[] = [
  "Assistant",
  "AI Council",
  "AI Credits",
  "Learning",
  "Memory",
  "Cloud Sync",
  "Resources",
  "Settings"
];

interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
}

interface SessionActivity {
  id: string;
  question: string;
  result: ChatResult;
}

function convertHistory(
  history: SavedMessage[]
): ChatMessage[] {
  return history.map(message => ({
    id: String(message.id),
    role: message.role,
    content: message.content
  }));
}

function App() {
  const [page, setPage] =
    useState<Page>("Assistant");

  const [assistantName, setAssistantName] =
    useState(
      () =>
        localStorage.getItem("sakhi-name")
        || "Sakhi"
    );

  const [language, setLanguage] =
    useState(
      () =>
        localStorage.getItem("sakhi-language")
        || "Hinglish"
    );

  const [externalContext, setExternalContext] =
    useState(
      () =>
        localStorage.getItem(
          "sakhi-external-context"
        ) === "true"
    );

  const [online, setOnline] = useState(false);
  const [busy, setBusy] = useState(false);
  const [loading, setLoading] = useState(false);
  const [input, setInput] = useState("");
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const [copiedId, setCopiedId] =
    useState<string | null>(null);

  const [conversationId, setConversationId] =
    useState<string | null>(null);

  const [conversations, setConversations] =
    useState<Conversation[]>([]);

  const [messages, setMessages] =
    useState<ChatMessage[]>([]);

  const [activity, setActivity] =
    useState<SessionActivity[]>([]);

  const [providers, setProviders] =
    useState<Provider[]>([]);

  const [usage, setUsage] =
    useState<UsageRecord[]>([]);

  const [memories, setMemories] =
    useState<MemoryRecord[]>([]);

  const [memoryKey, setMemoryKey] =
    useState("");

  const [memoryValue, setMemoryValue] =
    useState("");

  const [memoryCategory, setMemoryCategory] =
    useState("general");

  const [editingMemory, setEditingMemory] =
    useState<string | null>(null);

  const operationLock = useRef(false);

  const conversationEnd =
    useRef<HTMLDivElement>(null);

  const displayName =
    assistantName.trim() || "Sakhi";

  useEffect(() => {
    localStorage.setItem(
      "sakhi-name",
      assistantName
    );

    localStorage.setItem(
      "sakhi-language",
      language
    );

    localStorage.setItem(
      "sakhi-external-context",
      String(externalContext)
    );
  }, [
    assistantName,
    language,
    externalContext
  ]);

  useEffect(() => {
    void refreshDashboard();
    void refreshConversations();

    const timer = window.setInterval(
      checkHealth,
      10000
    );

    return () => {
      window.clearInterval(timer);
    };
  }, []);

  useEffect(() => {
    conversationEnd.current?.scrollIntoView({
      behavior: "smooth"
    });
  }, [messages, loading, page]);

  function beginOperation() {
    if (operationLock.current) {
      return false;
    }

    operationLock.current = true;
    setBusy(true);
    setError("");
    setNotice("");

    return true;
  }

  function endOperation() {
    operationLock.current = false;
    setBusy(false);
  }

  async function checkHealth() {
    try {
      const result = await getHealth();

      setOnline(
        result.status === "healthy"
      );
    } catch {
      setOnline(false);
    }
  }

  async function refreshDashboard() {
    await checkHealth();

    try {
      const [providerData, usageData] =
        await Promise.all([
          getProviders(),
          getUsage()
        ]);

      setProviders(providerData);
      setUsage(usageData);
    } catch {
      // Keep the previous dashboard data.
    }
  }

  async function refreshConversations() {
    try {
      setConversations(
        await getConversations()
      );
    } catch {
      setError(
        "Unable to load saved conversations."
      );
    }
  }

  async function refreshMemories() {
    try {
      setMemories(await getMemories());
    } catch {
      setError("Unable to load memories.");
    }
  }

  function navigate(nextPage: Page) {
    if (operationLock.current) return;

    setPage(nextPage);
    setError("");
    setNotice("");

    if (
      nextPage === "AI Council"
      || nextPage === "AI Credits"
    ) {
      void refreshDashboard();
    }

    if (nextPage === "Memory") {
      void refreshMemories();
    }

    if (nextPage === "Assistant") {
      void refreshConversations();
    }
  }

  function newChat() {
    if (operationLock.current) return;

    setConversationId(null);
    setMessages([]);
    setInput("");
    setError("");
    setNotice("");
    setCopiedId(null);
    setPage("Assistant");
  }

  async function openChat(id: string) {
    if (!beginOperation()) return;

    try {
      const history =
        await getConversationHistory(id);

      setConversationId(id);
      setMessages(convertHistory(history));
      setInput("");
      setCopiedId(null);
      setPage("Assistant");
    } catch {
      setError(
        "Unable to open this conversation."
      );
    } finally {
      endOperation();
    }
  }

  async function removeChat(id: string) {
    if (operationLock.current) return;

    const confirmed = window.confirm(
      "Permanently delete this conversation?"
    );

    if (!confirmed || !beginOperation()) {
      return;
    }

    try {
      const result =
        await deleteConversation(id);

      if (!result.success) {
        throw new Error("Delete failed");
      }

      if (conversationId === id) {
        setConversationId(null);
        setMessages([]);
        setInput("");
      }

      await refreshConversations();
      setNotice("Conversation deleted.");
    } catch {
      setError(
        "Unable to delete conversation."
      );
    } finally {
      endOperation();
    }
  }

  function friendlyError(
    result: ChatResult
  ) {
    if (
      result.council?.decision === "rejected"
    ) {
      return (
        "I couldn't produce a reliable answer. " +
        "Could you rephrase your question?"
      );
    }

    if (
      result.council?.decision
      === "insufficient_consensus"
    ) {
      return (
        "I couldn't confirm the answer confidently. " +
        "Please try again."
      );
    }

    return (
      "I'm unable to answer right now. " +
      "Please try again."
    );
  }

  async function handleSend() {
    const question = input.trim();

    if (!question || !beginOperation()) {
      return;
    }

    const messageId = crypto.randomUUID();

    setInput("");
    setLoading(true);

    setMessages(previous => [
      ...previous,
      {
        id: messageId,
        role: "user",
        content: question
      }
    ]);

    try {
      const result = await sendMessage(
        question,
        language,
        displayName,
        conversationId,
        externalContext
      );

      if (result.conversation_id) {
        setConversationId(
          result.conversation_id
        );
      }

      setMessages(previous => [
        ...previous,
        {
          id: crypto.randomUUID(),
          role: "assistant",
          content: result.success
            ? result.answer || "No answer received."
            : friendlyError(result)
        }
      ]);

      setActivity(previous => [
        ...previous,
        {
          id: messageId,
          question,
          result
        }
      ]);

      await refreshConversations();
      void refreshDashboard();

    } catch {
      setError(
        "Connection interrupted. Check saved " +
        "history before retrying the request."
      );

      // A failed connection does not prove that
      // the backend failed to process the message.
      await refreshConversations();

    } finally {
      setLoading(false);
      endOperation();
    }
  }

  async function copyAnswer(
    id: string,
    content: string
  ) {
    try {
      await navigator.clipboard.writeText(
        content
      );

      setCopiedId(id);
    } catch {
      setError("Unable to copy the answer.");
    }
  }

  function resetMemoryForm() {
    setMemoryKey("");
    setMemoryValue("");
    setMemoryCategory("general");
    setEditingMemory(null);
  }

  function editMemory(item: MemoryRecord) {
    if (operationLock.current) return;

    setEditingMemory(item.memory_key);
    setMemoryKey(item.memory_key);
    setMemoryValue(item.memory_value);
    setMemoryCategory(item.category);
    setNotice("");
    setError("");
  }

  async function handleSaveMemory() {
    const key = memoryKey.trim();
    const value = memoryValue.trim();

    if (!key || !value) {
      setError(
        "Memory name and value are required."
      );
      return;
    }

    if (!beginOperation()) return;

    try {
      const result = await saveMemory(
        key,
        value,
        memoryCategory.trim() || "general"
      );

      if (!result.success) {
        throw new Error("Save failed");
      }

      resetMemoryForm();
      await refreshMemories();

      setNotice("Memory saved.");
    } catch {
      setError("Unable to save memory.");
    } finally {
      endOperation();
    }
  }

  async function removeMemory(key: string) {
    if (operationLock.current) return;

    if (!window.confirm(
      `Delete saved memory "${key}"?`
    )) {
      return;
    }

    if (!beginOperation()) return;

    try {
      const result = await deleteMemory(key);

      if (!result.success) {
        throw new Error("Delete failed");
      }

      if (editingMemory === key) {
        resetMemoryForm();
      }

      await refreshMemories();
      setNotice("Memory deleted.");
    } catch {
      setError("Unable to delete memory.");
    } finally {
      endOperation();
    }
  }

  return (
    <div className="app">

      <aside className="sidebar">

        <div className="brand">
          SAKHI<span>.</span>
          <small>PERSONAL INTELLIGENCE</small>
        </div>

        <button
          className="new-chat-button"
          disabled={busy}
          onClick={newChat}
        >
          + New Chat
        </button>

        <nav className="navigation">
          {navigation.map(item => (
            <button
              key={item}
              disabled={busy}
              className={
                page === item
                  ? "nav-button active"
                  : "nav-button"
              }
              onClick={() => navigate(item)}
            >
              {item}
            </button>
          ))}
        </nav>

        <div className="history-section">

          <div className="history-heading">
            <span>Recent chats</span>

            <button
              className="icon-button"
              disabled={busy}
              onClick={refreshConversations}
              title="Refresh conversations"
            >
              ↻
            </button>
          </div>

          {conversations.length === 0 && (
            <p className="empty-history">
              No saved chats yet.
            </p>
          )}

          {conversations.map(chat => (
            <div
              key={chat.id}
              className={
                conversationId === chat.id
                  ? "history-item selected"
                  : "history-item"
              }
            >
              <button
                className="history-title"
                disabled={busy}
                title={chat.title}
                onClick={() => openChat(chat.id)}
              >
                {chat.title}
              </button>

              <button
                className="history-delete"
                disabled={busy}
                title="Delete conversation"
                aria-label={
                  `Delete ${chat.title}`
                }
                onClick={() =>
                  removeChat(chat.id)
                }
              >
                ×
              </button>
            </div>
          ))}

        </div>

        <div className="sidebar-footer">
          Development v0.4
        </div>

      </aside>

      <main className="main">

        <header className="header">
          <span>{page}</span>

          <div className="status">
            <span
              className={
                online
                  ? "status-dot"
                  : "status-dot disconnected"
              }
            />
            {online ? "Online" : "Offline"}
          </div>
        </header>

        {error && (
          <div className="error-message">
            {error}
          </div>
        )}

        {notice && (
          <div className="notice-message">
            {notice}
          </div>
        )}

        {page === "Assistant" && (
          <section className="assistant">

            {messages.length === 0
              && !loading && (
              <>
                <div className="orb-container">
                  <div className="orb-ring ring-one" />
                  <div className="orb-ring ring-two" />
                  <div className="orb-ring ring-three" />

                  <div className="orb">
                    <div className="waveform">
                      {Array.from(
                        { length: 15 },
                        (_, i) => (
                          <span
                            key={i}
                            style={{
                              height:
                                10 +
                                Math.abs(
                                  Math.sin(i * 0.7)
                                ) * 35,
                              animationDelay:
                                `${i * 0.08}s`
                            }}
                          />
                        )
                      )}
                    </div>
                  </div>
                </div>

                <h1>
                  Hello, I'm {displayName}.
                </h1>

                <p className="subtitle">
                  Your intelligence. Your rules.
                </p>
              </>
            )}

            <div className="conversation">

              {messages.map(message => (
                <article
                  className="conversation-item"
                  key={message.id}
                >
                  {message.role === "user" ? (
                    <div className="user-message">
                      <small>You</small>
                      <p>{message.content}</p>
                    </div>
                  ) : (
                    <div className="assistant-message">

                      <small>{displayName}</small>

                      <div className="answer-text">
                        <MessageRenderer
                          content={message.content}
                        />
                      </div>

                      <div className="message-actions">
                        <button
                          className="message-action"
                          onClick={() =>
                            copyAnswer(
                              message.id,
                              message.content
                            )
                          }
                        >
                          {copiedId === message.id
                            ? "Copied"
                            : "Copy"}
                        </button>
                      </div>

                    </div>
                  )}
                </article>
              ))}

              {loading && (
                <div className="processing">
                  <span className="spinner" />
                  {displayName} is thinking...
                </div>
              )}

              <div ref={conversationEnd} />

            </div>

            <form
              className="input-box"
              onSubmit={event => {
                event.preventDefault();
                void handleSend();
              }}
            >
              <input
                aria-label="Message"
                value={input}
                onChange={event =>
                  setInput(event.target.value)
                }
                placeholder={
                  `Ask ${displayName} anything...`
                }
                disabled={busy}
                maxLength={10000}
              />

              <button
                className="send-button"
                type="submit"
                aria-label="Send message"
                disabled={
                  busy || !input.trim()
                }
              >
                ↑
              </button>
            </form>

            <div className="context-indicator">
              {externalContext
                ? "Conversation context enabled"
                : "External context sharing off"}
            </div>

          </section>
        )}

        {page === "AI Council" && (
          <section className="dashboard">

            <h1>AI Council</h1>

            <p className="subtitle">
              Internal intelligence and evaluation.
            </p>

            <button
              className="secondary-button"
              onClick={refreshDashboard}
            >
              Refresh
            </button>

            {providers.map(provider => (
              <div
                className="provider-card"
                key={provider.id}
              >
                <div>
                  <h3>{provider.name}</h3>
                  <p>{provider.model}</p>
                </div>

                <span
                  className={
                    provider.statistics?.eligible
                      ? "approved"
                      : "offline"
                  }
                >
                  {provider.statistics?.eligible
                    ? "Eligible"
                    : provider.configured
                      ? "Restricted"
                      : "Not configured"}
                </span>
              </div>
            ))}

            <h2>Session activity</h2>

            {activity.length === 0 && (
              <p className="subtitle">
                No activity in this session.
              </p>
            )}

            {[...activity].reverse().map(item => (
              <div
                className="credit-card"
                key={item.id}
              >
                <h3>{item.question}</h3>

                <p>
                  Provider:{" "}
                  {item.result.provider
                    || "Unavailable"}
                </p>

                <p>
                  Model:{" "}
                  {item.result.model
                    || "Unavailable"}
                </p>

                <p>
                  Execution:{" "}
                  {item.result.execution_mode
                    || "Unknown"}
                </p>

                <p>
                  Answer tokens:{" "}
                  {item.result.usage?.total_tokens
                    ?? "Unknown"}
                </p>

                <p>
                  Latency:{" "}
                  {item.result.total_latency_ms
                    ?? item.result.latency_ms
                    ?? "Unknown"} ms
                </p>

                {item.result.council && (
                  <p>
                    Decision:{" "}
                    {item.result.council.decision}
                  </p>
                )}

                {item.result.votes?.map(vote => (
                  <div
                    className="votes"
                    key={vote.provider}
                  >
                    <div className="vote">
                      <b>{vote.provider}</b>
                      <span
                        className={
                          vote.verdict === "approve"
                            ? "approved"
                            : "offline"
                        }
                      >
                        {vote.verdict}
                      </span>
                    </div>

                    <p>{vote.reason}</p>

                    {vote.self_review && (
                      <small>Self-review</small>
                    )}
                  </div>
                ))}
              </div>
            ))}

          </section>
        )}

        {page === "AI Credits" && (
          <section className="dashboard">

            <h1>AI Credits</h1>

            <p className="subtitle">
              Local token budgets, not
              provider account balances.
            </p>

            <button
              className="secondary-button"
              onClick={refreshDashboard}
            >
              Refresh
            </button>

            {providers.map(provider => {
              const stats = provider.statistics;
              const budget =
                stats?.daily_budget ?? 0;
              const used =
                stats?.used_tokens ?? 0;

              const percent = budget > 0
                ? Math.min(
                    100,
                    used / budget * 100
                  )
                : 0;

              return (
                <div
                  className="credit-card"
                  key={provider.id}
                >
                  <h3>{provider.name}</h3>

                  <strong>
                    {stats
                      ? stats.remaining_budget
                          .toLocaleString()
                      : "Unknown"}
                  </strong>

                  <p>Remaining local tokens</p>

                  <div className="progress-track">
                    <div
                      className="progress-fill"
                      style={{
                        width: `${percent}%`
                      }}
                    />
                  </div>

                  <small>
                    {used.toLocaleString()}
                    {" / "}
                    {budget.toLocaleString()}
                    {" tokens used"}
                  </small>
                </div>
              );
            })}

            <h2>Recorded API activity</h2>

            {usage.map(item => (
              <div
                className="provider-card"
                key={item.provider}
              >
                <div>
                  <h3>{item.provider}</h3>
                  <p>
                    {item.total_requests} requests
                    {" · "}
                    {item.failed_requests} failed
                  </p>
                </div>

                <strong>
                  {item.total_tokens ?? "Unknown"}
                  {" tokens"}
                </strong>
              </div>
            ))}

          </section>
        )}

        {page === "Memory" && (
          <section className="dashboard">

            <h1>Memory</h1>

            <p className="subtitle">
              Manage what Sakhi remembers about you.
              Memories are stored on this device.
            </p>

            <div className="memory-summary">
              <strong>{memories.length}</strong>
              <span>Saved memories</span>
            </div>

            <div className="settings-card">

              <h2>
                {editingMemory
                  ? "Edit memory"
                  : "Add a memory"}
              </h2>

              <form
                onSubmit={event => {
                  event.preventDefault();
                  void handleSaveMemory();
                }}
              >
                <label htmlFor="memory-key">
                  Memory name
                </label>

                <input
                  id="memory-key"
                  value={memoryKey}
                  maxLength={100}
                  disabled={
                    busy || editingMemory !== null
                  }
                  placeholder="e.g. favourite_subject"
                  onChange={event =>
                    setMemoryKey(
                      event.target.value
                    )
                  }
                  required
                />

                <label htmlFor="memory-value">
                  What should Sakhi remember?
                </label>

                <textarea
                  id="memory-value"
                  value={memoryValue}
                  maxLength={2000}
                  disabled={busy}
                  placeholder="e.g. Computer Science"
                  onChange={event =>
                    setMemoryValue(
                      event.target.value
                    )
                  }
                  required
                />

                <label htmlFor="memory-category">
                  Category
                </label>

                <select
                  id="memory-category"
                  value={memoryCategory}
                  disabled={busy}
                  onChange={event =>
                    setMemoryCategory(
                      event.target.value
                    )
                  }
                >
                  {Array.from(new Set([
                    "general",
                    "personal",
                    "preferences",
                    "education",
                    "projects",
                    memoryCategory
                  ])).map(category => (
                    <option
                      key={category}
                      value={category}
                    >
                      {category}
                    </option>
                  ))}
                </select>

                <div className="memory-actions">

                  <button
                    className="primary-button"
                    type="submit"
                    disabled={busy}
                  >
                    Save memory
                  </button>

                  {editingMemory && (
                    <button
                      className="secondary-button"
                      type="button"
                      disabled={busy}
                      onClick={resetMemoryForm}
                    >
                      Cancel
                    </button>
                  )}

                </div>
              </form>

            </div>

            <h2>Saved memories</h2>

            {memories.length === 0 && (
              <div className="placeholder">
                <p>No memories saved yet.</p>
              </div>
            )}

            {memories.map(item => (
              <div
                className="memory-card"
                key={item.id}
              >
                <div className="memory-card-header">
                  <h3>{item.memory_key}</h3>
                  <span className="memory-category">
                    {item.category}
                  </span>
                </div>

                <p>{item.memory_value}</p>

                <div className="memory-actions">

                  <button
                    className="secondary-button"
                    disabled={busy}
                    onClick={() => editMemory(item)}
                  >
                    Edit
                  </button>

                  <button
                    className="danger-button"
                    disabled={busy}
                    onClick={() =>
                      removeMemory(item.memory_key)
                    }
                  >
                    Delete
                  </button>

                </div>
              </div>
            ))}

          </section>
        )}

        {page === "Settings" && (
          <section className="dashboard">

            <h1>Settings</h1>

            <div className="settings-card">

              <label htmlFor="assistant-name">
                Assistant name
              </label>

              <input
                id="assistant-name"
                maxLength={40}
                value={assistantName}
                onChange={event =>
                  setAssistantName(
                    event.target.value
                  )
                }
              />

              <label htmlFor="language">
                Preferred language
              </label>

              <select
                id="language"
                value={language}
                onChange={event =>
                  setLanguage(event.target.value)
                }
              >
                <option>Hinglish</option>
                <option>Hindi</option>
                <option>English</option>
              </select>

              <p className="saved">
                Preferences saved locally.
              </p>

            </div>

            <h2>Memory and privacy</h2>

            <div className="settings-card">

              <div className="toggle-row">
                <div>
                  <h3>External AI context</h3>
                  <p>
                    Allow recent conversation history
                    and relevant saved memories to be
                    sent to external AI providers.
                  </p>
                </div>

                <button
                  type="button"
                  role="switch"
                  aria-label="External AI context"
                  aria-checked={externalContext}
                  className={
                    externalContext
                      ? "toggle enabled"
                      : "toggle"
                  }
                  onClick={() =>
                    setExternalContext(
                      previous => !previous
                    )
                  }
                >
                  <span />
                </button>
              </div>

              <p className="privacy-note">
                Turning this off prevents additional
                saved context from being included.
                Your current message may still be
                sent to external AI providers.
              </p>

              <p className="privacy-note">
                Local chat history and memories
                are not encrypted in this version.
              </p>

            </div>

            <button
              className="secondary-button"
              onClick={newChat}
              disabled={busy}
            >
              Start a new conversation
            </button>

          </section>
        )}

        {![
          "Assistant",
          "AI Council",
          "AI Credits",
          "Memory",
          "Settings"
        ].includes(page) && (
          <section className="dashboard">

            <h1>{page}</h1>

            <div className="placeholder">
              <h2>Under development</h2>
              <p>
                This module will be implemented
                in a future milestone.
              </p>
            </div>

          </section>
        )}

      </main>
    </div>
  );
}

export default App;
