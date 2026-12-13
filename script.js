const searchBox = document.getElementById("searchBox");
const userIdInput = document.getElementById("userId");
const suggestionsBox = document.getElementById("suggestions");
const historyBox = document.getElementById("history");
const statsBox = document.getElementById("stats");
let debounceTimer = null;

function currentUser() {
  return userIdInput.value.trim() || "guest";
}

async function loadSuggestions() {
  const query = searchBox.value.trim();
  if (!query) {
    suggestionsBox.innerHTML = '<p class="empty">Type at least one character to see suggestions.</p>';
    renderHistory([]);
    return;
  }
  try {
    const params = new URLSearchParams({ q: query, user_id: currentUser(), limit: 5 });
    const response = await fetch(`/api/suggest?${params}`);
    const data = await response.json();
    if (!data.suggestions.length) {
      suggestionsBox.innerHTML = '<p class="empty">No matching words found.</p>';
    } else {
      suggestionsBox.innerHTML = data.suggestions.map(item => `
        <button class="suggestion" data-word="${item.word}">
          <span><span class="word">${item.word}</span>${item.personalized ? '<span class="tag">For you</span>' : ''}</span>
          <span class="meta">Frequency: ${item.frequency} · Score: ${item.score}</span>
        </button>`).join("");
      suggestionsBox.querySelectorAll("button").forEach(button => {
        button.addEventListener("click", () => chooseWord(button.dataset.word));
      });
    }
    renderHistory(data.history);
  } catch (error) {
    suggestionsBox.innerHTML = '<p class="empty">Could not connect to the server. Check that app.py is running.</p>';
  }
}

async function chooseWord(word) {
  await fetch("/api/search", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ user_id: currentUser(), word })
  });
  searchBox.value = word;
  await loadSuggestions();
}

function renderHistory(items) {
  historyBox.innerHTML = items.length
    ? items.map(word => `<span class="chip">${escapeHtml(word)}</span>`).join("")
    : '<span class="muted">No searches yet.</span>';
}

function escapeHtml(value) {
  return value.replace(/[&<>"']/g, char => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  })[char]);
}

async function loadStats() {
  const response = await fetch("/api/stats");
  const data = await response.json();
  statsBox.innerHTML = `<div><strong>${data.unique_words}</strong> unique words loaded</div>
    <div><strong>${data.users_with_history}</strong> users with history</div>
    <div><strong>${data.history_limit_per_user}</strong> recent searches stored per user</div>`;
}

searchBox.addEventListener("input", () => {
  clearTimeout(debounceTimer);
  debounceTimer = setTimeout(loadSuggestions, 100);
});
userIdInput.addEventListener("change", loadSuggestions);
loadStats();
