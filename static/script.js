let isSending = false;

// 🔘 Toggle
const toggle = document.getElementById("chat-toggle");
const widget = document.getElementById("chat-widget");
const closeBtn = document.getElementById("closeBtn");

toggle.onclick = () => widget.classList.toggle("hidden");
closeBtn.onclick = () => widget.classList.add("hidden");

// SEND MESSAGE
async function sendMessage() {
  if (isSending) return;

  let input = document.getElementById("userInput");
  let message = input.value.trim();

  if (!message) return;

  isSending = true;

  addMessage(message, "user");

  input.value = "";

  let typingDiv = addTyping();

  try {
    let res = await fetch("/chat", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({ message })
    });

    let data = await res.json();

    typingDiv.remove();

    typeMessage(formatText(data.reply), "bot");

  } catch {
    typingDiv.remove();
    addMessage("⚠️ Error", "bot");
  }

  isSending = false;
}

// ADD MESSAGE
function addMessage(text, sender) {
  let chatbox = document.getElementById("chatbox");

  let row = document.createElement("div");
  row.classList.add("message-row", sender);

  let bubble = document.createElement("div");
  bubble.classList.add("message");
  bubble.innerText = text;

  row.appendChild(bubble);
  chatbox.appendChild(row);

  chatbox.scrollTop = chatbox.scrollHeight;
}

// 🔥 TYPING DOTS
function addTyping() {
  let chatbox = document.getElementById("chatbox");

  let row = document.createElement("div");
  row.classList.add("message-row", "bot");

  let bubble = document.createElement("div");
  bubble.classList.add("message", "typing");
  bubble.innerHTML = "<span></span><span></span><span></span>";

  row.appendChild(bubble);
  chatbox.appendChild(row);

  chatbox.scrollTop = chatbox.scrollHeight;

  return row;
}

// ✨ TYPEWRITER
function typeMessage(text, sender) {
  let chatbox = document.getElementById("chatbox");

  let row = document.createElement("div");
  row.classList.add("message-row", sender);

  let bubble = document.createElement("div");
  bubble.classList.add("message");

  row.appendChild(bubble);
  chatbox.appendChild(row);

  let i = 0;

  function typing() {
    if (i < text.length) {
      let char = text[i];

      bubble.innerHTML += char === "\n" ? "<br>" : char;

      let delay = char.match(/[.!?]/) ? 200 : 15;

      i++;
      chatbox.scrollTop = chatbox.scrollHeight;

      setTimeout(typing, delay);
    }
  }

  typing();
}

// 🔧 Fix spacing
function formatText(text) {
  return text.replace(/([.!?])([A-Za-z])/g, "$1 $2");
}

// EVENTS
document.getElementById("sendBtn").onclick = sendMessage;

document.getElementById("userInput").addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    sendMessage();
  }
});