/* Admin dashboard: sign-in gate, stats, and simple CRUD tables. */

document.addEventListener("DOMContentLoaded", () => {
  const gate = document.getElementById("adminGate");
  const app = document.getElementById("adminApp");
  const loginForm = document.getElementById("adminLoginForm");
  const errorBox = document.getElementById("adminError");
  const logoutBtn = document.getElementById("adminLogout");

  let currentEntity = "facilities";

  function showApp() {
    gate.hidden = true;
    app.hidden = false;
    loadDashboard();
    loadEntity(currentEntity);
    loadFeedback();
  }

  // If already signed in as admin, skip the gate.
  const existingUser = AuthModule.getUser();
  if (existingUser && existingUser.role === "admin") {
    showApp();
  }

  loginForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    errorBox.hidden = true;
    try {
      const user = await AuthModule.login(
        document.getElementById("aEmail").value,
        document.getElementById("aPassword").value
      );
      if (user.role !== "admin") {
        throw new Error("This account does not have admin access.");
      }
      showApp();
    } catch (err) {
      errorBox.textContent = err.message || "Sign in failed.";
      errorBox.hidden = false;
    }
  });

  logoutBtn.addEventListener("click", () => AuthModule.logout());

  async function loadDashboard() {
    const res = await ApiModule.get("/admin/dashboard");
    const grid = document.getElementById("statsGrid");
    grid.innerHTML = "";
    Object.entries(res.data).forEach(([key, value]) => {
      const card = document.createElement("div");
      card.className = "stat-card";
      card.innerHTML = `<div class="stat-value">${value}</div><div class="stat-label">${key.replace(/_/g, " ")}</div>`;
      grid.appendChild(card);
    });
  }

  async function loadFeedback() {
    const res = await ApiModule.get("/admin/feedback");
    const body = document.getElementById("feedbackTableBody");
    body.innerHTML = "";
    res.data.forEach((f) => {
      const tr = document.createElement("tr");
      tr.innerHTML = `<td>${f.rating || ""}</td><td>${f.comment || ""}</td><td>${f.created_at || ""}</td>`;
      body.appendChild(tr);
    });
  }

  document.getElementById("entityTabs").addEventListener("click", (e) => {
    const btn = e.target.closest(".tab-btn");
    if (!btn) return;
    document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    currentEntity = btn.dataset.entity;
    loadEntity(currentEntity);
  });

  async function loadEntity(entity) {
    const res = await ApiModule.get(`/admin/${entity}`);
    const head = document.getElementById("entityTableHead");
    const body = document.getElementById("entityTableBody");
    head.innerHTML = "";
    body.innerHTML = "";

    const rows = res.data;
    if (!rows.length) {
      body.innerHTML = `<tr><td>No records yet.</td></tr>`;
      return;
    }

    const columns = Object.keys(rows[0]).filter((c) => c !== "id");
    head.innerHTML = columns.map((c) => `<th>${c}</th>`).join("") + "<th>Actions</th>";

    rows.forEach((row) => {
      const tr = document.createElement("tr");
      tr.innerHTML =
        columns.map((c) => `<td>${row[c] ?? ""}</td>`).join("") +
        `<td class="row-actions"><button class="danger" data-id="${row.id}">Delete</button></td>`;
      body.appendChild(tr);
    });

    body.querySelectorAll("button.danger").forEach((btn) => {
      btn.addEventListener("click", async () => {
        if (!confirm("Delete this record?")) return;
        await ApiModule.del(`/admin/${currentEntity}/${btn.dataset.id}`);
        loadEntity(currentEntity);
        loadDashboard();
      });
    });
  }
});
