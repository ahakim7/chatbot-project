async function sendMessage() {
  let input = document.getElementById("userInput");
  let message = input.value.trim();

  if (message === "") return;

  addMessage(message, "user");

  let response = await fetch("/chat", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({
      message: message
    })
  });

  let data = await response.json();

  addMessage(data.reply, "bot");

  input.value = "";
}

// Add message to UI
function addMessage(text, sender) {
  let chatbox = document.getElementById("chatbox");

  let div = document.createElement("div");
  div.classList.add("message", sender);
  div.innerText = text;

  chatbox.appendChild(div);
  chatbox.scrollTop = chatbox.scrollHeight;
}

// ⌨️ Enter to send (Shift+Enter = new line)
document.getElementById("userInput").addEventListener("keydown", function(event) {

  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    sendMessage();
  }

});