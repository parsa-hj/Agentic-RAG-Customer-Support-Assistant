const ordersContainer = document.getElementById("orders");
const refreshOrdersButton = document.getElementById("refresh-orders");

function createOrderCard(order) {
  const card = document.createElement("article");
  card.className = "order-card";

  card.innerHTML = `
    <div class="order-top">
      <span class="order-id">Order ${order.order_id}</span>
      <span class="status-pill">${order.status}</span>
    </div>
    <div class="order-meta"><strong>Items:</strong> ${order.item_summary}</div>
    <div class="order-meta"><strong>Location:</strong> ${order.location}</div>
    <div class="order-meta"><strong>ETA:</strong> ${order.eta}</div>
    <div class="order-meta"><strong>Carrier:</strong> ${order.carrier}</div>
    <div class="order-meta"><strong>Total:</strong> ${order.total}</div>
    <div class="order-meta"><strong>Last Update:</strong> ${order.last_update}</div>
    <div class="order-meta"><strong>Shipping Update:</strong> ${order.shipping_updates}</div>
  `;

  return card;
}

function renderOrders(orders) {
  ordersContainer.innerHTML = "";

  if (!Array.isArray(orders) || orders.length === 0) {
    const empty = document.createElement("div");
    empty.className = "empty-orders";
    empty.textContent = "No orders available right now.";
    ordersContainer.appendChild(empty);
    return;
  }

  for (const order of orders) {
    ordersContainer.appendChild(createOrderCard(order));
  }
}

async function fetchOrders() {
  refreshOrdersButton.disabled = true;
  try {
    const response = await fetch("/api/orders");
    if (!response.ok) {
      throw new Error("Orders request failed");
    }

    const orders = await response.json();
    renderOrders(orders);
  } catch (error) {
    ordersContainer.innerHTML = "";
    const empty = document.createElement("div");
    empty.className = "empty-orders";
    empty.textContent = "Could not load orders right now.";
    ordersContainer.appendChild(empty);
  } finally {
    refreshOrdersButton.disabled = false;
  }
}

refreshOrdersButton.addEventListener("click", fetchOrders);

fetchOrders();
