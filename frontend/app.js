
const STORAGE_KEY = "shopeaseDemoComplaints";
let complaints = JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]");

const $ = (id) => document.getElementById(id);

function saveComplaints() {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(complaints));
}

function escapeHTML(value) {
  return String(value).replace(/[&<>"']/g, (char) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;",
    '"': "&quot;", "'": "&#039;"
  })[char]);
}

function navigateTo(page) {
  document.querySelectorAll(".page").forEach(el => el.classList.add("hidden"));
  $(`${page}-page`).classList.remove("hidden");

  document.querySelectorAll(".nav-item").forEach(el => {
    el.classList.toggle("active", el.dataset.go === page);
  });

  const titles = {
    dashboard: "Dashboard",
    submit: "New complaint",
    history: "Complaint history"
  };
  $("page-title").textContent = titles[page];

  if (page === "dashboard") renderDashboard();
  if (page === "history") renderHistory();
}

document.addEventListener("click", event => {
  const button = event.target.closest("[data-go]");
  if (button) navigateTo(button.dataset.go);
});

function formatDate(date) {
  return new Date(date).toLocaleString();
}

function badge(urgency) {
  const value = ["high", "medium", "low"].includes(urgency) ? urgency : "low";
  return `<span class="pill ${value}">${value} urgency</span>`;
}

function complaintRow(item) {
  return `
    <div class="complaint-row">
      <div>
        <strong>${escapeHTML(item.customer || "Customer")}</strong>
        <p>${escapeHTML(item.message)}</p>
        <p>${escapeHTML(formatDate(item.createdAt))}</p>
      </div>
      <span class="pill category">${escapeHTML(item.category)}</span>
      ${badge(item.urgency)}
    </div>`;
}

function renderDashboard() {
  $("total-count").textContent = complaints.length;
  $("high-count").textContent = complaints.filter(c => c.urgency === "high").length;
  $("delivery-count").textContent = complaints.filter(c => c.category === "delivery").length;
  $("payment-count").textContent = complaints.filter(c => c.category === "payment").length;

  const recent = complaints.slice(0, 5);
  $("recent-list").innerHTML = recent.length
    ? recent.map(complaintRow).join("")
    : `<div class="empty">No complaints yet. Submit your first complaint to see the AI in action.</div>`;
}

function renderHistory() {
  const search = $("search-input").value.toLowerCase();
  const category = $("category-filter").value;
  const urgency = $("urgency-filter").value;

  const filtered = complaints.filter(c => {
    const matchesSearch = `${c.customer} ${c.message} ${c.summary}`.toLowerCase().includes(search);
    return matchesSearch &&
      (category === "all" || c.category === category) &&
      (urgency === "all" || c.urgency === urgency);
  });

  $("history-list").innerHTML = filtered.length
    ? filtered.map(complaintRow).join("")
    : `<div class="empty">No matching complaints found.</div>`;
}

$("complaint-form").addEventListener("submit", async event => {
  event.preventDefault();

  const message = $("complaint-message").value.trim();
  const customer = $("customer-name").value.trim();

  if (!message) return;

  const button = $("analyse-btn");
  button.disabled = true;
  button.textContent = "Analysing...";
  $("error-message").classList.add("hidden");
  $("result-card").classList.add("hidden");

  try {
    const response = await fetch("/ai/classify-complaint", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message })
    });

    if (!response.ok) {
      const detail = await response.text();
      throw new Error(`API error (${response.status}): ${detail}`);
    }

    const result = await response.json();

    const allowedCategories = ["delivery", "payment", "product", "other"];
    const allowedUrgencies = ["low", "medium", "high"];

    if (!allowedCategories.includes(result.category) ||
        !allowedUrgencies.includes(result.urgency) ||
        typeof result.summary !== "string") {
      throw new Error("The AI returned an unexpected response format.");
    }

    const item = {
      id: crypto.randomUUID(),
      customer,
      message,
      category: result.category,
      urgency: result.urgency,
      summary: result.summary,
      createdAt: new Date().toISOString()
    };

    complaints.unshift(item);
    saveComplaints();

    $("result-category").textContent = result.category;
    $("result-urgency").textContent = result.urgency;
    $("result-urgency").className = `pill ${result.urgency}`;
    $("result-summary").textContent = result.summary;
    $("result-card").classList.remove("hidden");

    renderDashboard();
  } catch (error) {
    $("error-message").textContent = error.message || "Something went wrong. Please try again.";
    $("error-message").classList.remove("hidden");
  } finally {
    button.disabled = false;
    button.textContent = "Analyse with AI →";
  }
});

["search-input", "category-filter", "urgency-filter"].forEach(id => {
  $(id).addEventListener("input", renderHistory);
  $(id).addEventListener("change", renderHistory);
});

renderDashboard();
