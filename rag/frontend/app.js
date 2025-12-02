const API_URL = "http://127.0.0.1:8000/ask";

const chatMessages = document.getElementById("chat-messages");
const chatInput = document.getElementById("chat-input");
const chatSend = document.getElementById("chat-send");

let currentLang = "en";

const translations = {
  en: {
    heroTitle: "Ask us about our university",
    heroSubtitle:
      "Fees, admissions, housing, scholarships and student life at UIR.",
    me: "ME",
    bot: "OUR ASSISTANT",
    placeholder: "Ask us anything about UIR...",
    hintPrefix: "Answer in English. ",
    fallback:
      "You can ask about fees, admissions, housing, scholarships and student life on campus."
  }
};

/* if you later add FR, extend translations and swap based on currentLang */

chatInput.placeholder = translations[currentLang].placeholder;

chatSend.addEventListener("click", () => sendMessage());
chatInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    sendMessage();
  }
});

chatInput.addEventListener("input", () => autoResize(chatInput));
autoResize(chatInput);

async function sendMessage(forcedText) {
  const rawText = (forcedText ?? chatInput.value).trim();
  if (!rawText) return;

  const t = translations[currentLang];
  const question = t.hintPrefix + rawText;

  appendMessage("user", rawText);
  chatInput.value = "";
  autoResize(chatInput);

  chatInput.disabled = true;
  chatSend.disabled = true;

  const typingId = appendTypingIndicator();

  try {
    const url = `${API_URL}?question=${encodeURIComponent(question)}`;
    const res = await fetch(url, {
      method: "POST",
      headers: { Accept: "application/json" }
    });
    const data = await res.json();
    removeMessage(typingId);

    const answer =
      (data && (data.answer || data.response)) || t.fallback;
    appendMessage("bot", answer);
  } catch (err) {
    removeMessage(typingId);
    appendMessage("bot", "Network error: " + err.message);
  } finally {
    chatInput.disabled = false;
    chatSend.disabled = false;
    chatInput.focus();
  }
}

let msgCounter = 0;

function appendMessage(role, text) {
  const id = `msg-${msgCounter++}`;
  const wrapper = document.createElement("div");
  wrapper.className = `message ${role}`;

  const meta = document.createElement("span");
  meta.className = "meta";
  meta.textContent =
    role === "user"
      ? translations[currentLang].me
      : translations[currentLang].bot;

  const bubble = document.createElement("div");
  bubble.className =
    role === "user" ? "bubble user-bubble" : "bubble bot-bubble";
  bubble.textContent = text;

  wrapper.id = id;
  wrapper.appendChild(meta);
  wrapper.appendChild(bubble);

  chatMessages.appendChild(wrapper);
  chatMessages.scrollTop = chatMessages.scrollHeight;

  return id;
}

function appendTypingIndicator() {
  const id = `msg-${msgCounter++}`;
  const wrapper = document.createElement("div");
  wrapper.className = "message bot";

  const meta = document.createElement("span");
  meta.className = "meta";
  meta.textContent = translations[currentLang].bot;

  const bubble = document.createElement("div");
  bubble.className = "bubble bot-bubble";
  bubble.textContent = "…";

  wrapper.id = id;
  wrapper.appendChild(meta);
  wrapper.appendChild(bubble);

  chatMessages.appendChild(wrapper);
  chatMessages.scrollTop = chatMessages.scrollHeight;

  return id;
}

function removeMessage(id) {
  const el = document.getElementById(id);
  if (el && el.parentNode) el.parentNode.removeChild(el);
}

function autoResize(textarea) {
  textarea.style.height = "auto";
  textarea.style.height = textarea.scrollHeight + "px";
}
