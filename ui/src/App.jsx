import { useEffect, useRef, useState } from "react";
import { recommend } from "./lib/api.js";
import "./index.css";

function Bubble({ msg }) {
  const isUser = msg.role === "user";
  return (
    <div className={`row ${isUser ? "right" : ""}`}>
      <div className={`bubble ${isUser ? "user" : "bot"}`}>
        <div style={{ whiteSpace: "pre-wrap", lineHeight: 1.45 }}>{msg.content}</div>
        {!isUser && msg.meta && (msg.meta.recommended_title || msg.meta.full_summary) && (
          <div className="meta">
            {msg.meta.recommended_title && (
              <div style={{ marginBottom: 6 }}>
                <span className="badge">Recommended title</span>
                <b>{msg.meta.recommended_title}</b>
              </div>
            )}
            {msg.meta.full_summary && (
              <>
                <div style={{ fontWeight: 600, marginBottom: 4 }}>Complete summary</div>
                <div style={{ fontSize: 14, whiteSpace: "pre-wrap" }}>{msg.meta.full_summary}</div>
              </>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

export default function App() {
  const [q, setQ] = useState("");
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState(null);
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      content:
        "Hello! I am your librarian. Choose your subject!",
    },
  ]);
  const scroller = useRef(null);

  useEffect(() => {
    if (scroller.current) {
      scroller.current.scrollTo({ top: scroller.current.scrollHeight, behavior: "smooth" });
    }
  }, [messages, loading]);

  async function onSend(e) {
    e.preventDefault();
    const text = q.trim();
    if (!text || loading) return;

    setMessages((m) => [...m, { role: "user", content: text }]);
    setQ("");
    setErr(null);
    setLoading(true);
    try {
      const res = await recommend(text);
      setMessages((m) => [...m, { role: "assistant", content: res.assistant_reply || " ", meta: res }]);
    } catch (e) {
      setErr(e?.message || "Network error");
      setMessages((m) => [...m, { role: "assistant", content: "Unable to answer. Check if error!" }]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="bg" style={{ minHeight: "100vh" }}>
      <div className="wrap">
        <div className="header">
          <div className="logo">@</div>
          <div>
            <div style={{ fontSize: 22, fontWeight: 800 }}>Smart Librarian</div>
            <div style={{ fontSize: 13, color: "#6b7280" }}>LLM chat</div>
          </div>
        </div>

        <div className="card">
          <div ref={scroller} className="chat">
            {messages.map((m, i) => (
              <Bubble key={i} msg={m} />
            ))}
            {loading && <div className="typing">Thinking...</div>}
          </div>

          {err && <div className="err">{err}</div>}

          <form onSubmit={onSend} className="footer">
            <input
              className="input"
              placeholder="Input your question"
              value={q}
              onChange={(e) => setQ(e.target.value)}
            />
            <button className="btn" disabled={!q.trim() || loading}>
              Enter
            </button>
          </form>

          <div className="examples">
            {[
              "I want a book about survival and dystopian society",
              "adventure and family",
              "classic scifi",
            ].map((ex) => (
              <button key={ex} className="example" onClick={() => setQ(ex)}>
                {ex}
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
