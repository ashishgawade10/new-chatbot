/* Wires up UI interactions for the main chat page. */

document.addEventListener("DOMContentLoaded", () => {
  const chatForm = document.getElementById("chatForm");
  const chatInput = document.getElementById("chatInput");
  const newChatBtn = document.getElementById("newChatBtn");
  const menuToggle = document.getElementById("menuToggle");
  const sidebar = document.getElementById("sidebar");
  const locationBtn = document.getElementById("locationBtn");

  if (chatForm) {
    chatForm.addEventListener("submit", (e) => {
      e.preventDefault();
      const text = chatInput.value;
      chatInput.value = "";
      ChatModule.sendMessage(text);
    });
  }

  document.querySelectorAll("[data-prompt]").forEach((btn) => {
    btn.addEventListener("click", () => {
      ChatModule.sendMessage(btn.dataset.prompt);
      if (sidebar) sidebar.classList.remove("open");
    });
  });

  if (newChatBtn) {
    newChatBtn.addEventListener("click", () => ChatModule.newChat());
  }

  if (menuToggle) {
    menuToggle.addEventListener("click", () => sidebar.classList.toggle("open"));
  }

  if (locationBtn) {
    locationBtn.addEventListener("click", async () => {
      try {
        const coords = await LocationModule.requestLocation();
        ChatModule.sendMessage(
          `Find restaurants and facilities near my location (${coords.latitude.toFixed(3)}, ${coords.longitude.toFixed(3)})`
        );
      } catch (err) {
        ChatModule.appendMessage({ sender: "bot", text: err.message });
      }
    });
  }
});
