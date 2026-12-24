
import { useEffect, useRef, useState } from "react";

import MessageRenderer from "./MessageRenderer";

import {
  getHealth,
  getProviders,
  getUsage,
  sendMessage
} from "./api";

import type {
  ChatResult,
  Provider,
  UsageRecord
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


interface ConversationItem {
  id: number;
  question: string;
  result: ChatResult;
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

  const [online, setOnline] = useState(false);

  const [loading, setLoading] = useState(false);

  const [input, setInput] = useState("");

  const [pendingQuestion, setPendingQuestion] =
    useState("");

  const [error, setError] = useState("");

  const [copiedId, setCopiedId] =
    useState<number | null>(null);

  const [providers, setProviders] =
    useState<Provider[]>([]);

  const [usage, setUsage] =
    useState<UsageRecord[]>([]);

  const [conversation, setConversation] =
    useState<ConversationItem[]>([]);

  const conversationEnd =
    useRef<HTMLDivElement>(null);

  const requestLock = useRef(false);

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

  }, [assistantName, language]);


  useEffect(() => {

    void refreshDashboard();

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

  }, [conversation, loading, page]);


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

      // Retain previous dashboard data.

    }
  }


  async function handleSend() {

    const question = input.trim();

    if (!question || requestLock.current) {
      return;
    }

    requestLock.current = true;

    setInput("");
    setPendingQuestion(question);
    setLoading(true);
    setError("");

    try {

      const result = await sendMessage(
        question,
        language,
        displayName
      );

      setConversation(previous => [
        ...previous,
        {
          id: Date.now(),
          question,
          result
        }
      ]);

      void refreshDashboard();

    } catch {

      setError(
        "I couldn't connect right now. " +
        "Please check the backend and try again."
      );

      setInput(question);

      await checkHealth();

    } finally {

      setPendingQuestion("");
      setLoading(false);
      requestLock.current = false;

    }
  }


  async function copyAnswer(
    id: number,
    answer: string
  ) {

    try {

      await navigator.clipboard.writeText(
        answer
      );

      setCopiedId(id);

    } catch {

      setError("Unable to copy the answer.");

    }
  }


  function getFriendlyError(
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
      "Please try again in a moment."
    );
  }


  return (

    <div className="app">

      {/* Sidebar */}

      <aside className="sidebar">

        <div className="brand">
          SAKHI<span>.</span>
          <small>
            PERSONAL INTELLIGENCE
          </small>
        </div>

        <nav className="navigation">

          {navigation.map(item => (

            <button
              key={item}
              className={
                page === item
                  ? "nav-button active"
                  : "nav-button"
              }
              onClick={() => {

                setPage(item);

                if (
                  item === "AI Council"
                  || item === "AI Credits"
                ) {
                  void refreshDashboard();
                }

              }}
            >
              {item}
            </button>

          ))}

        </nav>

        <div className="sidebar-footer">
          Development v0.3
        </div>

      </aside>


      {/* Main workspace */}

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


        {/* Assistant page */}

        {page === "Assistant" && (

          <section className="assistant">

            {conversation.length === 0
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


            {/* Conversation history */}

            <div className="conversation">

              {conversation.map(item => (

                <article
                  className="conversation-item"
                  key={item.id}
                >

                  <div className="user-message">

                    <small>You</small>

                    <p>{item.question}</p>

                  </div>


                  <div className="assistant-message">

                    <small>{displayName}</small>

                    {/* Markdown and LaTeX rendering */}

                    <div className="answer-text">

                      <MessageRenderer
                        content={
                          item.result.success
                            ? item.result.answer || ""
                            : getFriendlyError(
                                item.result
                              )
                        }
                      />

                    </div>


                    {/* Message actions */}

                    {item.result.success
                      && item.result.answer && (

                      <div className="message-actions">

                        <button
                          className="message-action"
                          onClick={() =>
                            copyAnswer(
                              item.id,
                              item.result.answer || ""
                            )
                          }
                        >

                          {copiedId === item.id
                            ? "Copied"
                            : "Copy"}

                        </button>

                      </div>

                    )}

                  </div>

                </article>

              ))}


              {/* Processing indicator */}

              {loading && (

                <article className="conversation-item">

                  <div className="user-message">

                    <small>You</small>

                    <p>{pendingQuestion}</p>

                  </div>

                  <div className="processing">

                    <span className="spinner" />

                    {displayName} is thinking...

                  </div>

                </article>

              )}

              <div ref={conversationEnd} />

            </div>


            {error && (

              <div className="error-message">

                {error}

              </div>

            )}


            {/* Message input */}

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
                disabled={loading}
                maxLength={10000}
              />

              <button
                className="send-button"
                type="submit"
                aria-label="Send message"
                disabled={
                  loading || !input.trim()
                }
              >
                ↑
              </button>

            </form>

          </section>

        )}


        {/* AI Council dashboard */}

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

            {conversation.length === 0 && (

              <p className="subtitle">
                No activity in this session.
              </p>

            )}


            {[...conversation]
              .reverse()
              .map(item => (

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
                  {item.result.local_execution
                    ? "Local"
                    : item.result.votes
                      ? "Council"
                      : "Direct"}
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

                      <small>
                        Self-review
                      </small>

                    )}

                  </div>

                ))}

              </div>

            ))}

          </section>

        )}


        {/* AI Credits dashboard */}

        {page === "AI Credits" && (

          <section className="dashboard">

            <h1>AI Credits</h1>

            <p className="subtitle">
              Local daily token budgets,
              not provider account balances.
            </p>

            <button
              className="secondary-button"
              onClick={refreshDashboard}
            >
              Refresh
            </button>


            {providers.map(provider => {

              const stats =
                provider.statistics;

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

                    {stats
                      ? `${used.toLocaleString()} / ${
                          budget.toLocaleString()
                        } tokens used`
                      : "Usage unavailable"}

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


        {/* Settings page */}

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

              <button
                className="secondary-button"
                disabled={loading}
                onClick={() => {

                  setConversation([]);
                  setCopiedId(null);
                  setError("");

                }}
              >
                Clear current conversation
              </button>

            </div>

          </section>

        )}


        {/* Future modules */}

        {![
          "Assistant",
          "AI Council",
          "AI Credits",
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
