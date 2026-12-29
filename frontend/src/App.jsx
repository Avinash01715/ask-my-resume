import { useEffect, useRef, useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

// Backend API base URL (set VITE_API_URL in production; empty uses Vite proxy in dev)
const API_BASE_URL = (import.meta.env.VITE_API_URL || "").replace(/\/+$/, "");

// Safe markdown components for assistant replies
const markdownComponents = {
  a: ({ node, ...props }) => (
    <a {...props} target="_blank" rel="noopener noreferrer" />
  ),
  table: ({ node, ...props }) => (
    <div className="table-wrap">
      <table {...props} />
    </div>
  ),
};

// Starter questions shown on the empty welcome screen
const suggestions = [
  "Give a quick summary of Avinash",
  "What are the key technical skills?",
  "Tell me about notable projects",
  "What is the education background?",
];

export default function App() {
  // List of chat messages: each item has { role: "user" | "assistant", text }
  const [messages, setMessages] = useState([]);
  // Current text typed inside the input box
  const [input, setInput] = useState("");
  // True while waiting for the FastAPI backend to reply
  const [isLoading, setIsLoading] = useState(false);

  // Used to smoothly scroll to the bottom when a new message arrives
  const chatEndRef = useRef(null);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isLoading]);

  // Send a question to the backend /chat API
  async function sendMessage(text) {
    const question = text.trim();
    if (!question || isLoading) return;

    // Show the user's message immediately and clear the input
    setMessages((prev) => [...prev, { role: "user", text: question }]);
    setInput("");
    setIsLoading(true);

    try {
      const response = await fetch(`${API_BASE_URL}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question }),
      });

      if (!response.ok) {
        throw new Error(`Server error (${response.status})`);
      }

      const data = await response.json();
      const answer = data.answer || "No answer received.";

      setMessages((prev) => [...prev, { role: "assistant", text: answer }]);
    } catch (error) {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text: `Sorry, something went wrong: ${error.message}`,
          isError: true,
        },
      ]);
    } finally {
      setIsLoading(false);
    }
  }

  // Handle form submit (Send button click)
  function handleSubmit(event) {
    event.preventDefault();
    sendMessage(input);
  }

  // Press Enter to send; Shift + Enter adds a new line
  function handleKeyDown(event) {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      sendMessage(input);
    }
  }

  // Clear the conversation and return to the welcome screen
  function startNewChat() {
    setMessages([]);
    setInput("");
  }

  return (
    <div className="app">
      {/* Top header bar */}
      <header className="header">
        <span className="title">Ask My Resume</span>
        {messages.length > 0 && (
          <button className="new-chat-btn" onClick={startNewChat}>
            New chat
          </button>
        )}
      </header>

      {/* Main chat area */}
      <main className="chat-area">
        {messages.length === 0 ? (
          // Welcome screen when there are no messages yet
          <div className="welcome">
            <h1>Ask anything about Avinash Sharma&apos;s resume</h1>
            <p>Get answers about experience, skills, projects, and education.</p>

            <div className="suggestions">
              {suggestions.map((item) => (
                <button
                  key={item}
                  className="suggestion-btn"
                  onClick={() => sendMessage(item)}
                >
                  {item}
                </button>
              ))}
            </div>
          </div>
        ) : (
          // Conversation messages
          <div className="messages">
            {messages.map((msg, index) => (
              <div key={index} className={`message ${msg.role}`}>
                {msg.role === "assistant" && (
                  <div className="avatar" aria-hidden="true">
                    AI
                  </div>
                )}
                <div
                  className={`bubble ${msg.isError ? "error" : ""} ${msg.role === "assistant" && !msg.isError ? "markdown" : ""
                    }`}
                >
                  {msg.role === "assistant" && !msg.isError ? (
                    <ReactMarkdown
                      remarkPlugins={[remarkGfm]}
                      components={markdownComponents}
                    >
                      {msg.text}
                    </ReactMarkdown>
                  ) : (
                    msg.text
                  )}
                </div>
              </div>
            ))}

            {/* Simple loading indicator while the AI responds */}
            {isLoading && (
              <div className="message assistant">
                <div className="avatar" aria-hidden="true">
                  AI
                </div>
                <div className="bubble thinking">Thinking...</div>
              </div>
            )}

            <div ref={chatEndRef} />
          </div>
        )}
      </main>

      {/* Bottom message input box */}
      <footer className="input-area">
        <form className="input-box" onSubmit={handleSubmit}>
          <textarea
            rows={1}
            placeholder="Message about the resume..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            disabled={isLoading}
          />
          <button
            type="submit"
            className="send-btn"
            disabled={!input.trim() || isLoading}
            aria-label="Send message"
          >
            ↑
          </button>
        </form>
        <p className="hint">Answers are based only on Avinash Sharma&apos;s resume.</p>
      </footer>
    </div>
  );
}
