const chat = document.getElementById("chat");
const form = document.getElementById("chat-form");
const input = document.getElementById("chat-input");
const domainList = document.getElementById("domain-list");
const examplesBox = document.getElementById("examples-box");
const examplesTitle = document.getElementById("examples-title");
const examplesList = document.getElementById("examples-list");

const DOMAIN_COLORS = {
  "E-commerce & Orders": "#3B5BDB",
  "Banking & Finance": "#2F9E68",
  "Healthcare": "#C2484F",
  "Education": "#7C5CBF",
  "Travel & Hospitality": "#D98E3B",
  "IT & Tech Support": "#2AA7B8",
};

function colorFor(domain) {
  return DOMAIN_COLORS[domain] || "#6B7280";
}

// ---- Sidebar: load domains + example questions ----
async function loadDomains() {
  try {
    const res = await fetch("/domains");
    const data = await res.json();

    Object.keys(data).forEach((domain) => {
      const btn = document.createElement("button");
      btn.className = "domain-btn";
      btn.type = "button";
      btn.innerHTML = `<span class="domain-dot" style="background:${colorFor(domain)}"></span>${domain}`;
      btn.addEventListener("click", () => showExamples(domain, data[domain], btn));
      domainList.appendChild(btn);
    });
  } catch (err) {
    console.error("Could not load domains", err);
  }
}

function showExamples(domain, questions, activeBtn) {
  document.querySelectorAll(".domain-btn").forEach((b) => b.classList.remove("active"));
  activeBtn.classList.add("active");

  examplesTitle.textContent = `Try asking · ${domain}`;
  examplesList.innerHTML = "";
  questions.forEach((q) => {
    const chip = document.createElement("button");
    chip.type = "button";
    chip.className = "example-chip";
    chip.textContent = q;
    chip.addEventListener("click", () => {
      input.value = q;
      form.requestSubmit();
    });
    examplesList.appendChild(chip);
  });
  examplesBox.hidden = false;
}

// ---- Chat ----
function addUserMessage(text) {
  const msg = document.createElement("div");
  msg.className = "msg user";
  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.textContent = text;
  msg.appendChild(bubble);
  chat.appendChild(msg);
  chat.scrollTop = chat.scrollHeight;
}

function addTypingIndicator() {
  const msg = document.createElement("div");
  msg.className = "msg bot";
  msg.id = "typing-indicator";
  msg.innerHTML = `<div class="bubble"><div class="typing"><span></span><span></span><span></span></div></div>`;
  chat.appendChild(msg);
  chat.scrollTop = chat.scrollHeight;
}

function removeTypingIndicator() {
  const el = document.getElementById("typing-indicator");
  if (el) el.remove();
}

function addBotMessage(result) {
  const msg = document.createElement("div");
  msg.className = "msg bot";

  const pct = Math.round((result.score || 0) * 100);
  const lowClass = (result.score || 0) < 0.3 ? "low" : "";

  const badge = result.domain
    ? `<div class="domain-badge" style="background:${colorFor(result.domain)}">${result.domain}</div>`
    : "";

  msg.innerHTML = `
    <div class="bubble">
      ${badge}
      <div>${result.answer}</div>
      <div class="match-readout ${lowClass}">
        <span>match ${pct}%</span>
        <div class="match-bar"><div class="match-fill" style="width:${pct}%"></div></div>
      </div>
    </div>
  `;
  chat.appendChild(msg);
  chat.scrollTop = chat.scrollHeight;
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const question = input.value.trim();
  if (!question) return;

  addUserMessage(question);
  input.value = "";
  addTypingIndicator();

  try {
    const res = await fetch("/get_answer", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question }),
    });
    const result = await res.json();
    removeTypingIndicator();
    addBotMessage(result);
  } catch (err) {
    removeTypingIndicator();
    addBotMessage({ answer: "Something went wrong reaching the server.", score: 0, domain: null });
  }
});

loadDomains();
