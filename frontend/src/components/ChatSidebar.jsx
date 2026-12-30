
import {
  Bot,
  Plus,
  MessageSquare,
  PanelLeftClose,
  Sparkles,
} from "lucide-react";

export default function ChatSidebar({
  conversations,
  activeId,
  onNewChat,
  onSelectChat,
  collapsed,
  onToggle,
}) {
  return (
    <aside className={`chat-sidebar ${collapsed ? "collapsed" : ""}`}>
      <div className="sidebar-brand">
        <div className="brand-icon">
          <Bot size={23} />
        </div>

        {!collapsed && (
          <div className="brand-text">
            <h2>AuditFlow</h2>
            <span>AI WORKSPACE</span>
          </div>
        )}

        <button
          className="sidebar-toggle"
          onClick={onToggle}
          title="Toggle sidebar"
        >
          <PanelLeftClose size={18} />
        </button>
      </div>

      <button className="new-chat-button" onClick={onNewChat}>
        <Plus size={19} />
        {!collapsed && "New conversation"}
      </button>

      {!collapsed && (
        <>
          <div className="sidebar-section-label">YOUR CONVERSATIONS</div>

          <div className="conversation-list">
            {conversations.map((conversation) => (
              <button
                key={conversation.id}
                className={`conversation-item ${
                  activeId === conversation.id ? "active" : ""
                }`}
                onClick={() => onSelectChat(conversation.id)}
                title={conversation.title}
              >
                <MessageSquare size={17} />
                <span>{conversation.title}</span>
              </button>
            ))}
          </div>

          <div className="sidebar-bottom">
            <div className="sidebar-ai-card">
              <div className="sidebar-ai-icon">
                <Sparkles size={18} />
              </div>
              <div>
                <strong>AI-powered workspace</strong>
                <p>Your intelligent audit companion.</p>
              </div>
            </div>
          </div>
        </>
      )}
    </aside>
  );
}
