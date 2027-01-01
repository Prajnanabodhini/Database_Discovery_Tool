for (const form of document.querySelectorAll("[data-operator-form]")) {
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const data = new URLSearchParams(new FormData(form));
    const error = form.querySelector("[data-operator-error]");
    const button = form.querySelector('button[type="submit"]');
    button.disabled = true;
    if (error) error.hidden = true;
    try {
      const response = await fetch(form.action, {
        method: "POST",
        body: data,
        redirect: "manual"
      });
      if (response.type === "opaqueredirect" || (response.status === 401 && !error)) {
        window.location.assign(form.dataset.success);
        return;
      }
    } catch {
      // Keep the current page so the operator can retry.
    } finally {
      button.disabled = false;
    }
    if (error) error.hidden = false;
  });
}
