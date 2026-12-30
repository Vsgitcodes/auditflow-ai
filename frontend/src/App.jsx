
import remarkGfm from "remark-gfm";
import { useEffect, useRef, useState } from "react";
import ReactMarkdown from "react-markdown";
import {
  Bot,
  Send,
  Sparkles,
  Paperclip,
  UserRound,
  Plus,
  ArrowDown,
  LoaderCircle,
  ShieldCheck,
  PanelLeft,
} from "lucide-react";

import ChatSidebar from "./components/ChatSidebar";
import { sendChatMessage } from "./services/chatService";

import "./App.css";

const suggestions = [
  {
    title: "Client information",
    description: "Show me all registered clients",
    icon: "users",
  },
  {
    title: "Invoice verification",
    description: "Explain how invoice verification works",
    icon: "file",
  },
  {
    title: "Engagement overview",
    description: "Help me understand audit engagements",
    icon: "briefcase",
  },
];

const createConversation = () => ({
  id: crypto.randomUUID(),
  title: "New conversation",
  messages: [],
});

export default function App() {
  const [conversations, setConversations] = useState(() => {
    const first = createConversation();
    return [first];
  });

  const [activeId, setActiveId] = useState(() => null);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);

  const messagesEndRef = useRef(null);
  const textareaRef = useRef(null);

  const activeConversation =
    conversations.find((item) => item.id === activeId) ||
    conversations[0];

  useEffect(() => {
    if (!activeId && conversations.length > 0) {
      setActiveId(conversations[0].id);
    }
  }, [activeId, conversations]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: "smooth",
    });
  }, [activeConversation?.messages, loading]);

  const updateConversation = (id, updater) => {
    setConversations((previous) =>
      previous.map((conversation) =>
        conversation.id === id ? updater(conversation) : conversation
      )
    );
  };

  const handleNewChat = () => {
    if (loading) return;

    const conversation = createConversation();

    setConversations((previous) => [conversation, ...previous]);
    setActiveId(conversation.id);
    setInput("");
    setError("");
  };

  const handleSend = async (messageOverride) => {
    const message = (messageOverride ?? input).trim();

    if (!message || loading || !activeConversation) return;

    const conversationId = activeConversation.id;

    const userMessage = {
      id: crypto.randomUUID(),
      role: "user",
      content: message,
    };

    updateConversation(conversationId, (conversation) => ({
      ...conversation,
      title:
        conversation.messages.length === 0
          ? message.slice(0, 35) + (message.length > 35 ? "..." : "")
          : conversation.title,
      messages: [...conversation.messages, userMessage],
    }));

    setInput("");
    setError("");
    setLoading(true);

    try {
      const answer = await sendChatMessage(conversationId, message);

      updateConversation(conversationId, (conversation) => ({
        ...conversation,
        messages: [
          ...conversation.messages,
          {
            id: crypto.randomUUID(),
            role: "assistant",
            content: answer,
          },
        ],
      }));
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to connect to AuditFlow AI. Please check that your backend is running."
      );
    } finally {
      setLoading(false);
      textareaRef.current?.focus();
    }
  };

  const handleKeyDown = (event) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      handleSend();
    }
  };

  const messages = activeConversation?.messages || [];
  const hasMessages = messages.length > 0;

  return (
    <div className="app-layout">
      <ChatSidebar
        conversations={conversations}
        activeId={activeId}
        onNewChat={handleNewChat}
        onSelectChat={(id) => {
          if (!loading) {
            setActiveId(id);
            setError("");
          }
        }}
        collapsed={sidebarCollapsed}
        onToggle={() => setSidebarCollapsed(!sidebarCollapsed)}
      />

      <main className="chat-main">
        <header className="chat-header">
          <div className="header-left">
            <button
              className="mobile-sidebar-button"
              onClick={() => setSidebarCollapsed(!sidebarCollapsed)}
            >
              <PanelLeft size={20} />
            </button>

            <div>
              <h1>AI Assistant</h1>
              <p>Your intelligent audit workspace companion</p>
            </div>
          </div>

          <div className="header-right">
            <div className="status-indicator">
              <span />
              AI Assistant
            </div>

            <div className="profile-avatar">VS</div>
          </div>
        </header>

        <section className="chat-content">
          {!hasMessages ? (
            <div className="welcome-screen">
              <div className="welcome-icon">
                <Bot size={34} />
                <span><Sparkles size={15} /></span>
              </div>

              <div className="welcome-heading">
                <div className="welcome-eyebrow">
                  <Sparkles size={14} />
                  INTELLIGENCE FOR YOUR WORKSPACE
                </div>

                <h2>
                  Good to see you.
                  <br />
                  <span>How can I help today?</span>
                </h2>

                <p>
                  Ask questions about your clients, engagements, invoices,
                  and audit workflows.
                </p>
              </div>

              <div className="suggestion-grid">
                {suggestions.map((suggestion) => (
                  <button
                    className="suggestion-card"
                    key={suggestion.title}
                    onClick={() => handleSend(suggestion.description)}
                  >
                    <div className="suggestion-icon">
                      <Sparkles size={18} />
                    </div>
                    <div>
                      <strong>{suggestion.title}</strong>
                      <p>{suggestion.description}</p>
                    </div>
                  </button>
                ))}
              </div>

              <div className="welcome-note">
                <ShieldCheck size={16} />
                Your assistant uses the information available in your
                AuditFlow workspace.
              </div>
            </div>
          ) : (
            <div className="messages-container">
              {messages.map((message) => (
                <div
                  className={`message-row ${message.role}`}
                  key={message.id}
                >
                  <div className={`message-avatar ${message.role}`}>
                    {message.role === "assistant" ? (
                      <Bot size={19} />
                    ) : (
                      <UserRound size={18} />
                    )}
                  </div>

                  <div className="message-body">
                    <span className="message-author">
                      {message.role === "assistant"
                        ? "AuditFlow AI"
                        : "You"}
                    </span>

                    <div className="message-bubble">
                      <ReactMarkdown remarkPlugins={[remarkGfm]}>
                        {message.content}
                      </ReactMarkdown>
                    </div>
                  </div>
                </div>
              ))}

              {loading && (
                <div className="message-row assistant">
                  <div className="message-avatar assistant">
                    <Bot size={19} />
                  </div>

                  <div className="message-body">
                    <span className="message-author">AuditFlow AI</span>
                    <div className="typing-indicator">
                      <LoaderCircle size={17} className="spin" />
                      Thinking...
                    </div>
                  </div>
                </div>
              )}

              <div ref={messagesEndRef} />
            </div>
          )}
        </section>

        <footer className="chat-footer">
          {error && (
            <div className="error-message">
              {error}
            </div>
          )}

          <div className="composer">
            <textarea
              ref={textareaRef}
              value={input}
              onChange={(event) => setInput(event.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Message AuditFlow AI..."
              rows={1}
              disabled={loading}
            />

            <div className="composer-actions">
              <span className="composer-hint">
                <kbd>Enter</kbd> to send · <kbd>Shift + Enter</kbd> for new line
              </span>

              <button
                className="send-button"
                onClick={() => handleSend()}
                disabled={!input.trim() || loading}
                title="Send message"
              >
                {loading ? (
                  <LoaderCircle size={19} className="spin" />
                ) : (
                  <Send size={19} />
                )}
              </button>
            </div>
          </div>

          <p className="footer-disclaimer">
            AuditFlow AI can make mistakes. Verify important information
            before relying on it.
          </p>
        </footer>
      </main>
    </div>
  );
}
