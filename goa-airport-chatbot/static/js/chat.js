/* Chat rendering + sending logic. */

const ChatModule = (() => {
  let sessionId = localStorage.getItem("airport_session_id") || null;

  const messagesEl = () => document.getElementById("messages");
  const welcomeEl = () => document.getElementById("welcomeScreen");
  const typingEl = () => document.getElementById("typingIndicator");

  function hideWelcome() {
    const w = welcomeEl();
    if (w) w.style.display = "none";
  }

  function escapeHtml(str) {
    const div = document.createElement("div");
    div.textContent = str;
    return div.innerHTML;
  }

  function renderCards(data, clickable) {
    if (!data || data.length === 0) return null;
    const wrap = document.createElement("div");
    wrap.className = "data-cards";

    data.slice(0, 5).forEach((item) => {
      const label = item.name || item.title || item.question || item.flight_number || "Item";
      const sub = item.location || item.status || item.message || item.answer || "";

      const card = document.createElement(clickable ? "button" : "div");
      card.className = "data-card" + (clickable ? " data-card-clickable" : "");
      if (clickable) card.type = "button";

      const strong = document.createElement("strong");
      strong.textContent = String(label);
      card.appendChild(strong);
      if (sub) card.appendChild(document.createTextNode(` — ${sub}`));

      if (clickable) {
        card.addEventListener("click", () => sendMessage(String(label)));
      }
      wrap.appendChild(card);
    });
    return wrap;
  }

  function appendMessage({ sender, text, source, data, messageId }) {
    hideWelcome();
    const wrap = document.createElement("div");
    wrap.className = `msg ${sender}`;

    const bubble = document.createElement("div");
    bubble.className = "msg-bubble";
    bubble.textContent = text;

    const meta = document.createElement("div");
    meta.className = "msg-meta";

    const time = document.createElement("span");
    time.textContent = new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
    meta.appendChild(time);

    if (sender === "bot") {
      const actions = document.createElement("div");
      actions.className = "msg-actions";
      actions.innerHTML = `
        <button data-action="copy" title="Copy">&#128203;</button>
        <button data-action="helpful" title="Helpful">&#128077;</button>
        <button data-action="not_helpful" title="Not helpful">&#128078;</button>
      `;
      actions.addEventListener("click", (e) => {
        const btn = e.target.closest("button");
        if (!btn) return;
        const action = btn.dataset.action;
        if (action === "copy") {
          navigator.clipboard.writeText(text);
        } else if (action === "helpful" || action === "not_helpful") {
          actions.querySelectorAll("button[data-action='helpful'], button[data-action='not_helpful']")
            .forEach((b) => b.classList.remove("active"));
          btn.classList.add("active");
          ApiModule.post("/feedback", {
            session_id: sessionId,
            message_id: messageId,
            rating: action,
          }).catch(() => {});
        }
      });
      meta.appendChild(actions);
    }

    const inner = document.createElement("div");
    inner.style.width = "100%";
    inner.appendChild(bubble);
    if (source && data && data.length) {
      // Only "clarification" cards (e.g. "which airport?") are clickable quick
      // replies - other data (facility/restaurant listings, etc.) is informational.
      const cardsEl = renderCards(data, source === "clarification");
      if (cardsEl) inner.appendChild(cardsEl);
    }
    inner.appendChild(meta);

    wrap.appendChild(inner);
    messagesEl().appendChild(wrap);
    messagesEl().parentElement.scrollTop = messagesEl().parentElement.scrollHeight;
  }

  function setTyping(isTyping) {
    const el = typingEl();
    if (!el) return;
    el.hidden = !isTyping;
    if (isTyping) {
      el.closest(".chat-window").scrollTop = el.closest(".chat-window").scrollHeight;
    }
  }

  async function sendMessage(text) {
    if (!text || !text.trim()) return;
    appendMessage({ sender: "user", text });
    setTyping(true);

    const sendBtn = document.querySelector(".send-btn");
    if (sendBtn) sendBtn.disabled = true;

    try {
      const res = await ApiModule.post("/chat", { message: text, session_id: sessionId });
      sessionId = res.session_id;
      localStorage.setItem("airport_session_id", sessionId);
      appendMessage({
        sender: "bot",
        text: res.message,
        source: res.source,
        data: res.data,
        messageId: res.message_id,
      });
    } catch (err) {
      const msg = (err && err.message) || "Sorry, something went wrong. Please try again.";
      appendMessage({ sender: "bot", text: msg });
    } finally {
      setTyping(false);
      if (sendBtn) sendBtn.disabled = false;
    }
  }

  function newChat() {
    sessionId = null;
    localStorage.removeItem("airport_session_id");
    messagesEl().innerHTML = "";
    const w = welcomeEl();
    if (w) w.style.display = "block";
  }

  return { sendMessage, newChat, appendMessage };
})();
