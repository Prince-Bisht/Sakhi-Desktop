
import { useEffect, useState } from "react";
import "./App.css";

type Page =
  | "Assistant"
  | "AI Council"
  | "Learning"
  | "AI Credits"
  | "Memory"
  | "Cloud Sync"
  | "Resources"
  | "Settings";

const navigation: { name: Page; icon: string }[] = [
  { name: "Assistant", icon: "◉" },
  { name: "AI Council", icon: "◎" },
  { name: "Learning", icon: "◇" },
  { name: "AI Credits", icon: "◈" },
  { name: "Memory", icon: "▤" },
  { name: "Cloud Sync", icon: "☁" },
  { name: "Resources", icon: "▦" },
  { name: "Settings", icon: "⚙" },
];

const providers = [
  { name: "ChatGPT", role: "Reasoning and planning" },
  { name: "Gemini", role: "Multimodal intelligence" },
  { name: "Claude", role: "Coding and auditing" },
  { name: "Perplexity", role: "Research and verification" },
  { name: "DeepSeek", role: "Logic and mathematics" },
];

const descriptions: Partial<Record<Page, string>> = {
  Learning: "Autonomous training and model evaluation will appear here.",
  "AI Credits": "Provider usage, budgets and credit limits will appear here.",
  Memory: "Your private memories and preferences will appear here.",
  "Cloud Sync": "MEGA model synchronization will appear here.",
  Resources: "CPU, RAM, storage and training resource usage will appear here.",
};

function App() {
  const [page, setPage] = useState<Page>("Assistant");

  const [assistantName, setAssistantName] = useState(
    () => localStorage.getItem("sakhi-name") || "Sakhi"
  );

  const [language, setLanguage] = useState(
    () => localStorage.getItem("sakhi-language") || "Hinglish"
  );

  const [input, setInput] = useState("");
  const [message, setMessage] = useState("");

  useEffect(() => {
    localStorage.setItem("sakhi-name", assistantName);
    localStorage.setItem("sakhi-language", language);
  }, [assistantName, language]);

  const displayName = assistantName.trim() || "Sakhi";

  function handleSend() {
    if (!input.trim()) return;

    setMessage(
      "Your message: " + input +
      "\n\nAI providers are not connected yet."
    );

    setInput("");
  }

  return (
    <div className="app">

      <aside className="sidebar">

        <div className="brand">
          SAKHI<span>.</span>
          <small>PERSONAL INTELLIGENCE</small>
        </div>

        <nav className="navigation">
          {navigation.map((item) => (
            <button
              key={item.name}
              className={
                page === item.name
                  ? "nav-button active"
                  : "nav-button"
              }
              onClick={() => setPage(item.name)}
            >
              <span className="nav-icon">
                {item.icon}
              </span>
              {item.name}
            </button>
          ))}
        </nav>

        <div className="sidebar-footer">
          <span className="status-dot" />
          Development v0.1
        </div>

      </aside>

      <main className="main">

        <header className="header">
          <span>{page}</span>
          <span className="status">
            <span className="status-dot" />
            Development mode
          </span>
        </header>

        {page === "Assistant" && (
          <section className="assistant">

            <div className="orb-container">
              <div className="orb-ring ring-one" />
              <div className="orb-ring ring-two" />
              <div className="orb-ring ring-three" />

              <div className="orb">
                <div className="waveform">
                  {Array.from({ length: 15 }, (_, i) => (
                    <span
                      key={i}
                      style={{
                        height:
                          10 + Math.abs(Math.sin(i * 0.7)) * 35,
                        animationDelay: `${i * 0.08}s`,
                      }}
                    />
                  ))}
                </div>
              </div>
            </div>

            <h1>Hello, I'm {displayName}.</h1>

            <p className="subtitle">
              Your intelligence. Your rules.
            </p>

            <div className="stats-grid">

              <div className="stat-card">
                <span>AI Council</span>
                <strong>0/5</strong>
                <small>Providers connected</small>
              </div>

              <div className="stat-card">
                <span>Sakhi Core</span>
                <strong>0%</strong>
                <small>Training not started</small>
              </div>

            </div>

            {message && (
              <div className="response" role="status">
                {message}
              </div>
            )}

            <form
              className="input-box"
              onSubmit={(event) => {
                event.preventDefault();
                handleSend();
              }}
            >
              <input
                aria-label="Message"
                value={input}
                onChange={(event) =>
                  setInput(event.target.value)
                }
                placeholder={`Ask ${displayName} anything...`}
              />

              <button
                className="send-button"
                type="submit"
                disabled={!input.trim()}
                aria-label="Send message"
              >
                ↑
              </button>
            </form>

          </section>
        )}

        {page === "AI Council" && (
          <section className="dashboard">

            <h1>AI Council</h1>

            <p className="subtitle">
              Five external intelligence providers.
            </p>

            {providers.map((provider) => (
              <div
                className="provider-card"
                key={provider.name}
              >
                <div>
                  <h3>{provider.name}</h3>
                  <p>{provider.role}</p>
                </div>

                <span className="offline">
                  Not connected
                </span>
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
                onChange={(event) =>
                  setAssistantName(event.target.value)
                }
              />

              <label htmlFor="language">
                Preferred language
              </label>

              <select
                id="language"
                value={language}
                onChange={(event) =>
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

          </section>
        )}

        {page !== "Assistant" &&
          page !== "AI Council" &&
          page !== "Settings" && (
            <section className="dashboard">
              <h1>{page}</h1>
              <div className="placeholder">
                <h2>Under development</h2>
                <p>{descriptions[page]}</p>
              </div>
            </section>
          )}

      </main>
    </div>
  );
}

export default App;
