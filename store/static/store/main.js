// Haat store: small enhancements. Everything still works without JavaScript.
(function () {
  "use strict";

  const toast = document.getElementById("toast");
  const countEl = document.getElementById("cart-count");
  let toastTimer;

  function showToast(text, isError) {
    if (!toast) return;
    toast.textContent = text;
    toast.classList.toggle("is-error", !!isError);
    toast.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { toast.hidden = true; }, 3000);
  }

  function setCount(n) { if (countEl && n !== undefined) countEl.textContent = n; }

  function post(form) {
    return fetch(form.action, {
      method: "POST",
      body: new FormData(form),
      headers: { "X-Requested-With": "XMLHttpRequest" },
      credentials: "same-origin",
    }).then((r) => r.json());
  }

  // Add to cart without leaving the page (product page goes to the cart instead).
  document.querySelectorAll("form.js-add").forEach((form) => {
    form.addEventListener("submit", (e) => {
      if (form.classList.contains("buy-form")) return; // normal submit, lands on cart
      e.preventDefault();
      post(form)
        .then((data) => { setCount(data.cart_count); showToast(data.message, !data.ok); })
        .catch(() => form.submit());
    });
  });

  // Quantity stepper on the product page.
  document.querySelectorAll(".stepper").forEach((box) => {
    const input = box.querySelector("input");
    box.querySelectorAll(".step").forEach((btn) => {
      btn.addEventListener("click", () => {
        const min = parseInt(input.min || "1", 10);
        const max = parseInt(input.max || "99", 10);
        const next = (parseInt(input.value, 10) || min) + parseInt(btn.dataset.step, 10);
        input.value = Math.min(max, Math.max(min, next));
      });
    });
  });

  // Update cart quantities in place.
  document.querySelectorAll("form.js-qty").forEach((form) => {
    const input = form.querySelector("input");
    input.addEventListener("change", () => {
      post(form)
        .then((data) => {
          const row = form.closest("tr");
          setCount(data.cart_count);
          if (data.quantity === 0) {
            row.remove();
            if (!document.querySelector("tr[data-row]")) location.reload();
          } else {
            input.value = data.quantity;
            row.querySelector(".line-subtotal").textContent = Number(data.subtotal).toLocaleString("en-IN", { minimumFractionDigits: 2 });
          }
          const total = document.getElementById("cart-total");
          if (total) total.textContent = Number(data.total).toLocaleString("en-IN", { minimumFractionDigits: 2 });
        })
        .catch(() => form.submit());
    });
  });

  // Fade server messages after a few seconds.
  const msgs = document.querySelector(".messages");
  if (msgs) setTimeout(() => { msgs.hidden = true; }, 5000);
})();
