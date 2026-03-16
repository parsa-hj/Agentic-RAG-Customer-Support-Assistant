const chat = document.getElementById("chat");
const form = document.getElementById("chat-form");
const input = document.getElementById("message");
const send = document.getElementById("send");

function addBubble(text, cls) {
  const div = document.createElement("div");
  div.className = `bubble ${cls}`;
  div.textContent = text;
  chat.appendChild(div);
  chat.scrollTop = chat.scrollHeight;
  return div;
}

function addThinkingBubble() {
  return addBubble("Model is thinking...", "assistant thinking");
}

addBubble(
  "Hi. Ask me about your order status or shipping delays.",
  "assistant",
);

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const message = input.value.trim();
  if (!message) return;

  addBubble(message, "user");
  input.value = "";
  send.disabled = true;
  const thinkingBubble = addThinkingBubble();

  try {
    const response = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message }),
    });

    if (!response.ok) {
      throw new Error("Request failed");
    }

    const data = await response.json();
    thinkingBubble.remove();
    addBubble(data.response || "No response generated.", "assistant");
  } catch (error) {
    thinkingBubble.remove();
    addBubble("I ran into a temporary issue. Please try again.", "assistant");
  } finally {
    send.disabled = false;
    input.focus();
  }
});
