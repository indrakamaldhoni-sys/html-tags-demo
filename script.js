const menuGrid = document.querySelector("#menu-grid");
const selectionCount = document.querySelector("#menu-selection-count");
const priceFormatter = new Intl.NumberFormat("en-IN", {
  style: "currency",
  currency: "INR",
  maximumFractionDigits: 0,
});
const CART_KEY = "saffron-stone-cart";
let cart = [];
let menuItemsById = new Map();

try {
  const savedCart = JSON.parse(localStorage.getItem(CART_KEY) || "[]");
  if (Array.isArray(savedCart)) {
    cart = savedCart.filter((item) =>
      item && typeof item.id === "string" && Number.isInteger(item.quantity) &&
      item.quantity >= 1 && item.quantity <= 10,
    );
  }
} catch (error) {
  console.error("Could not read the saved order cart.", error);
}

function saveCart() {
  try {
    localStorage.setItem(CART_KEY, JSON.stringify(cart));
  } catch (error) {
    console.error("Could not save the order cart.", error);
  }
}

function updateOrderCount() {
  const count = cart.reduce((total, item) => total + item.quantity, 0);
  document.querySelectorAll("[data-order-count]").forEach((element) => {
    element.textContent = count;
  });
}
updateOrderCount();

function addToCart(itemId) {
  const existing = cart.find((item) => item.id === itemId);
  if (existing) {
    if (existing.quantity >= 10) {
      const feedback = document.querySelector("#cart-feedback");
      if (feedback) feedback.textContent = "You can order up to 10 of each item.";
      return;
    }
    existing.quantity += 1;
  } else {
    cart.push({ id: itemId, quantity: 1 });
  }
  saveCart();
  updateOrderCount();
  renderOrderCart();
  const feedback = document.querySelector("#cart-feedback");
  if (feedback) feedback.textContent = `${menuItemsById.get(itemId).name} added to your order.`;
}

document.querySelectorAll("[data-year]").forEach((element) => {
  element.textContent = new Date().getFullYear();
});

const menuToggle = document.querySelector(".menu-toggle");
const primaryNav = document.querySelector("#primary-nav");
if (menuToggle && primaryNav) {
  menuToggle.addEventListener("click", () => {
    const isOpen = menuToggle.getAttribute("aria-expanded") === "true";
    menuToggle.setAttribute("aria-expanded", String(!isOpen));
    menuToggle.setAttribute("aria-label", isOpen ? "Open navigation" : "Close navigation");
    primaryNav.classList.toggle("is-open", !isOpen);
  });

  primaryNav.querySelectorAll("a").forEach((link) => {
    link.addEventListener("click", () => {
      menuToggle.setAttribute("aria-expanded", "false");
      menuToggle.setAttribute("aria-label", "Open navigation");
      primaryNav.classList.remove("is-open");
    });
  });
}

function renderMenu(items) {
  menuGrid.replaceChildren();
  selectionCount.textContent = `${items.length} ${items.length === 1 ? "item" : "items"}`;

  if (!items.length) {
    const empty = document.createElement("p");
    empty.className = "menu-status";
    empty.textContent = "This menu is being refreshed. Please check back soon.";
    menuGrid.append(empty);
    return;
  }

  items.forEach((item, index) => {
    const card = document.createElement("article");
    card.className = "dish-card";
    card.style.animationDelay = `${index * 35}ms`;

    const imageWrap = document.createElement("div");
    imageWrap.className = "dish-image-wrap";
    const image = document.createElement("img");
    image.className = "dish-image";
    image.src = item.image;
    image.alt = item.image_alt;
    image.loading = "lazy";
    const imageFallback = document.createElement("span");
    imageFallback.className = "image-fallback";
    imageFallback.textContent = item.image_alt;
    image.addEventListener("error", () => {
      image.remove();
      imageWrap.classList.add("image-unavailable");
      imageWrap.append(imageFallback);
    }, { once: true });
    imageWrap.append(image);

    const meta = document.createElement("div");
    meta.className = "dish-meta";
    const title = document.createElement("h3");
    title.textContent = item.name;
    const price = document.createElement("span");
    price.className = "dish-price";
    price.textContent = priceFormatter.format(item.price);
    meta.append(title, price);

    const description = document.createElement("p");
    description.className = "dish-description";
    description.textContent = item.description;
    const label = document.createElement("span");
    label.className = "dish-category";
    label.textContent = item.course || item.category;
    const addButton = document.createElement("button");
    addButton.className = "add-to-order";
    addButton.type = "button";
    addButton.dataset.itemId = item.id;
    addButton.setAttribute("aria-label", `Add ${item.name} to order`);
    addButton.textContent = "Add to order +";
    card.append(imageWrap, meta, description, label, addButton);
    menuGrid.append(card);
  });
}

if (menuGrid) {
  const category = menuGrid.dataset.category;
  fetch("/api/menu")
    .then((response) => {
      if (!response.ok) throw new Error("The menu could not be loaded.");
      return response.json();
    })
    .then((items) => {
      menuItemsById = new Map(items.map((item) => [item.id, item]));
      renderMenu(items.filter((item) => item.category === category));
      updateOrderCount();
    })
    .catch((error) => {
      const status = document.createElement("p");
      status.className = "menu-status";
      status.textContent = "We couldn't load this menu just now. Please refresh the page to try again.";
      menuGrid.replaceChildren(status);
      console.error(error);
    });
}

if (menuGrid) {
    menuGrid.addEventListener("click", (event) => {
      const button = event.target.closest(".add-to-order");
      if (button) addToCart(button.dataset.itemId);
    });
}

const orderItems = document.querySelector("#order-items");
const orderForm = document.querySelector("#order-form");
const orderMessage = document.querySelector("#order-message");
const orderSubtotal = document.querySelector("#order-subtotal");
const orderSummary = document.querySelector("#order-summary");
const orderEmpty = document.querySelector("#order-empty");
const checkoutEmptyNote = document.querySelector("#checkout-empty-note");

function renderOrderCart() {
    if (!orderItems || !orderSubtotal) return;
    orderItems.replaceChildren();
    const availableItems = cart.filter((entry) => menuItemsById.has(entry.id));
    if (availableItems.length !== cart.length) {
      cart = availableItems;
      saveCart();
      updateOrderCount();
    }

    if (!cart.length) {
      if (orderEmpty) orderEmpty.hidden = false;
      if (orderSummary) orderSummary.hidden = true;
      if (orderForm) orderForm.hidden = true;
      if (checkoutEmptyNote) checkoutEmptyNote.hidden = false;
      return;
    }

    if (orderEmpty) orderEmpty.hidden = true;
    if (orderSummary) orderSummary.hidden = false;
    if (orderForm) orderForm.hidden = false;
    if (checkoutEmptyNote) checkoutEmptyNote.hidden = true;
    let subtotal = 0;

    cart.forEach((entry) => {
      const item = menuItemsById.get(entry.id);
      const lineTotal = item.price * entry.quantity;
      subtotal += lineTotal;

      const row = document.createElement("article");
      row.className = "order-item";
      const details = document.createElement("div");
      details.className = "order-item-details";
      const title = document.createElement("h3");
      title.textContent = item.name;
      const price = document.createElement("span");
      price.textContent = `${priceFormatter.format(item.price)} each`;
      details.append(title, price);

      const controls = document.createElement("div");
      controls.className = "quantity-controls";
      const decrease = document.createElement("button");
      decrease.type = "button";
      decrease.dataset.cartAction = "decrease";
      decrease.dataset.itemId = entry.id;
      decrease.setAttribute("aria-label", `Remove one ${item.name}`);
      decrease.textContent = "−";
      const quantity = document.createElement("span");
      quantity.textContent = entry.quantity;
      const increase = document.createElement("button");
      increase.type = "button";
      increase.dataset.cartAction = "increase";
      increase.dataset.itemId = entry.id;
      increase.setAttribute("aria-label", `Add one ${item.name}`);
      increase.textContent = "+";
      const remove = document.createElement("button");
      remove.type = "button";
      remove.dataset.cartAction = "remove";
      remove.dataset.itemId = entry.id;
      remove.className = "remove-order-item";
      remove.textContent = "Remove";
      controls.append(decrease, quantity, increase, remove);

      const linePrice = document.createElement("strong");
      linePrice.textContent = priceFormatter.format(lineTotal);
      row.append(details, controls, linePrice);
      orderItems.append(row);
    });

    orderSubtotal.textContent = priceFormatter.format(subtotal);
}

if (orderItems) {
    fetch("/api/menu")
      .then((response) => {
        if (!response.ok) throw new Error("Menu prices could not be loaded.");
        return response.json();
      })
      .then((items) => {
        menuItemsById = new Map(items.map((item) => [item.id, item]));
        updateOrderCount();
        renderOrderCart();
      })
      .catch((error) => {
        const status = document.createElement("p");
        status.className = "menu-status";
        status.textContent = "We couldn't load current prices. Please refresh the page to try again.";
        orderItems.replaceChildren(status);
        console.error(error);
      });

    orderItems.addEventListener("click", (event) => {
      const button = event.target.closest("[data-cart-action]");
      if (!button) return;
      const entry = cart.find((item) => item.id === button.dataset.itemId);
      if (!entry) return;
      if (button.dataset.cartAction === "remove" || (button.dataset.cartAction === "decrease" && entry.quantity === 1)) {
        cart = cart.filter((item) => item.id !== entry.id);
      } else if (button.dataset.cartAction === "decrease") {
        entry.quantity -= 1;
      } else if (button.dataset.cartAction === "increase" && entry.quantity < 10) {
        entry.quantity += 1;
      }
      saveCart();
      updateOrderCount();
      renderOrderCart();
    });
}

if (orderForm) {
    orderForm.addEventListener("submit", async (event) => {
      event.preventDefault();
      orderMessage.className = "form-message";
      orderMessage.textContent = "";
      const submitButton = orderForm.querySelector('button[type="submit"]');
      submitButton.disabled = true;
      submitButton.setAttribute("aria-busy", "true");
      const formFields = Object.fromEntries(new FormData(orderForm));

      try {
        const response = await fetch("/api/orders", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ ...formFields, items: cart }),
        });
        const result = await response.json();
        if (!response.ok) throw new Error(result.error || "We couldn't place your order.");
        cart = [];
        saveCart();
        updateOrderCount();
        renderOrderCart();
        orderForm.reset();
        setFormMessage(
          orderMessage,
          `Order request #${result.order_id} received. Your food subtotal is ${priceFormatter.format(result.subtotal)}. We’ll call to confirm delivery availability and the final total.`,
          true,
        );
      } catch (error) {
        const message = error instanceof TypeError
          ? "We couldn't reach the restaurant just now. Please try again in a moment."
          : error.message;
        setFormMessage(orderMessage, message, false);
      } finally {
        submitButton.disabled = false;
        submitButton.removeAttribute("aria-busy");
      }
    });
}

function setFormMessage(element, message, isSuccess) {
  element.textContent = message;
  element.className = `form-message is-visible ${isSuccess ? "is-success" : "is-error"}`;
}

function attachJsonForm(form, endpoint, messageElement, confirmation) {
  if (!form) return;

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    messageElement.className = "form-message";
    messageElement.textContent = "";
    const submitButton = form.querySelector('button[type="submit"]');
    submitButton.disabled = true;
    submitButton.setAttribute("aria-busy", "true");

    try {
      const response = await fetch(endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(Object.fromEntries(new FormData(form))),
      });
      const result = await response.json();
      if (!response.ok) throw new Error(result.error || "We couldn't save your request.");
      setFormMessage(messageElement, confirmation(result), true);
      form.reset();
    } catch (error) {
      const message = error instanceof TypeError
        ? "We couldn't reach the restaurant just now. Please try again in a moment."
        : error.message;
      setFormMessage(messageElement, message, false);
    } finally {
      submitButton.disabled = false;
      submitButton.removeAttribute("aria-busy");
    }
  });
}

const reservationForm = document.querySelector("#reservation-form");
if (reservationForm) {
  const dateInput = reservationForm.elements.date;
  const today = new Date();
  dateInput.min = `${today.getFullYear()}-${String(today.getMonth() + 1).padStart(2, "0")}-${String(today.getDate()).padStart(2, "0")}`;
}
attachJsonForm(
  reservationForm,
  "/api/reservations",
  document.querySelector("#form-message"),
  (result) => `Thanks, ${result.name}! Your reservation request for ${result.guests} ${result.guests === 1 ? "guest" : "guests"} on ${result.date} at ${result.time} is saved. We'll be in touch to confirm.`,
);

attachJsonForm(
  document.querySelector("#grievance-form"),
  "/api/grievances",
  document.querySelector("#grievance-message"),
  () => "Thank you for sharing this with us. Your message has been received by the restaurant team.",
);
