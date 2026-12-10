// Cliente de la SPA del lab. Habla con los servicios a través del gateway nginx (/api/*).
// Nota de seguridad: el token se guarda en localStorage a propósito para el lab
// (robo por XSS). Una app real usaría cookies HttpOnly + SameSite o memoria.

const API = {
  auth: "/api/auth",
  users: "/api/users",
  catalog: "/api/catalog",
  orders: "/api/orders",
  payments: "/api/payments",
};

const $ = (id) => document.getElementById(id);

function getToken() {
  return localStorage.getItem("lab_token");
}

async function api(path, { method = "GET", body, auth = true } = {}) {
  const headers = { "Content-Type": "application/json" };
  if (auth && getToken()) headers["Authorization"] = `Bearer ${getToken()}`;
  const resp = await fetch(path, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });
  const text = await resp.text();
  let data;
  try { data = JSON.parse(text); } catch { data = text; }
  return { status: resp.status, data };
}

function show(elementId, value) {
  $(elementId).textContent = typeof value === "string" ? value : JSON.stringify(value, null, 2);
}

function renderSession() {
  const token = getToken();
  $("session").textContent = token ? `sesión activa (${token.slice(0, 25)}...)` : "sin sesión";
}

// --- Tabs ------------------------------------------------------------------
document.querySelectorAll(".tab").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".tab").forEach((b) => b.classList.remove("active"));
    document.querySelectorAll(".panel").forEach((p) => p.classList.remove("active"));
    btn.classList.add("active");
    $(`tab-${btn.dataset.tab}`).classList.add("active");
  });
});

// --- Login ------------------------------------------------------------------
$("btn-login").addEventListener("click", async () => {
  const r = await api(`${API.auth}/login`, {
    method: "POST",
    auth: false,
    body: { username: $("login-user").value, password: $("login-pass").value },
  });
  if (r.status === 200) {
    localStorage.setItem("lab_token", r.data.access_token);
    renderSession();
  }
  show("login-out", r);
});

$("btn-register").addEventListener("click", async () => {
  const r = await api(`${API.auth}/register`, {
    method: "POST",
    auth: false,
    body: { username: $("login-user").value, password: $("login-pass").value },
  });
  show("login-out", r);
});

$("btn-logout").addEventListener("click", () => {
  localStorage.removeItem("lab_token");
  renderSession();
  show("login-out", "sesión cerrada");
});

// --- Productos ----------------------------------------------------------------
function renderProducts(products) {
  const out = $("products-out");
  if (!Array.isArray(products)) { out.innerHTML = ""; show("products-out", products); return; }
  out.innerHTML = "<ul>" + products
    .map((p) => `<li><b>#${p.id}</b> ${p.name ?? ""} — ${p.description ?? ""} — $${p.price ?? ""}</li>`)
    .join("") + "</ul>";
}

$("btn-products").addEventListener("click", async () => {
  const r = await api(`${API.catalog}/products`, { auth: false });
  renderProducts(r.data);
});

$("btn-search").addEventListener("click", async () => {
  const r = await api(`${API.catalog}/search?q=${encodeURIComponent($("search-q").value)}`, { auth: false });
  renderProducts(r.data);
});

// --- Pedidos ------------------------------------------------------------------
$("btn-new-order").addEventListener("click", async () => {
  const r = await api(`${API.orders}/orders`, {
    method: "POST",
    body: { product_id: Number($("order-product").value), qty: Number($("order-qty").value) },
  });
  show("orders-out", r);
});

$("btn-my-orders").addEventListener("click", async () => {
  const r = await api(`${API.orders}/orders`);
  show("orders-out", r);
});

$("btn-pay").addEventListener("click", async () => {
  const r = await api(`${API.payments}/pay`, {
    method: "POST",
    body: {
      order_id: Number($("pay-order").value),
      card_number: $("pay-card").value,
      cvv: $("pay-cvv").value,
      amount: Number($("pay-amount").value),
    },
  });
  show("orders-out", r);
});

// --- SSRF ---------------------------------------------------------------------
$("btn-ssrf").addEventListener("click", async () => {
  const r = await api(`${API.catalog}/fetch?url=${encodeURIComponent($("ssrf-url").value)}`, { auth: false });
  show("ssrf-out", r);
});

// --- Admin --------------------------------------------------------------------
$("btn-users").addEventListener("click", async () => {
  const r = await api(`${API.users}/users`);
  show("admin-out", r);
});

renderSession();
