const form = document.querySelector("#auth-form");
const username = document.querySelector("#username");
const password = document.querySelector("#password");
const errorMessage = document.querySelector("#form-error");
const submitButton = document.querySelector("#submit-button");
const passwordToggle = document.querySelector("#toggle-password");
let setupMode = false;

function setMode(isSetup) {
  setupMode = isSetup;
  document.querySelector("#top-mode").textContent = isSetup ? "Create account" : "Sign in";
  document.querySelector("#form-title").textContent = isSetup ? "Create your account" : "Sign in to Atlas";
  document.querySelector("#form-description").textContent = isSetup
    ? "Create a new account in this shared knowledge workspace."
    : "Enter your workspace credentials to continue.";
  document.querySelector("#submit-label").textContent = isSetup ? "Create account" : "Sign in";
  document.querySelector("#password-hint").textContent = isSetup ? "5 characters minimum" : "";
  document.querySelector("#setup-note").hidden = !isSetup;
  document.querySelector("#auth-footer").textContent = isSetup ? "WORKSPACE REGISTRATION" : "ATLAS · LOCAL ACCESS";
  document.querySelector("#form-eyebrow").textContent = isSetup ? "JOIN YOUR WORKSPACE" : "WELCOME BACK";
  document.querySelector("#switch-prompt").textContent = isSetup ? "Already have an account?" : "New to Atlas?";
  document.querySelector("#switch-mode").textContent = isSetup ? "Sign in" : "Create an account";
  password.autocomplete = isSetup ? "new-password" : "current-password";
  password.minLength = isSetup ? 5 : 1;
}

fetch("/api/auth/status", { cache: "no-store" })
  .then((response) => response.json())
  .then((status) => {
    if (status.authenticated) {
      window.location.replace("/");
      return;
    }
    setMode(status.setupRequired);
    document.body.classList.add("auth-ready");
    username.focus();
  })
  .catch(() => {
    errorMessage.textContent = "Unable to reach Atlas. Make sure the Python server is running, then refresh.";
    document.body.classList.add("auth-ready");
  });

document.querySelector("#switch-mode").addEventListener("click", () => {
  setMode(!setupMode);
  errorMessage.textContent = "";
  password.value = "";
  password.focus();
});

passwordToggle.addEventListener("click", () => {
  const showing = password.type === "text";
  password.type = showing ? "password" : "text";
  passwordToggle.setAttribute("aria-label", showing ? "Show password" : "Hide password");
  passwordToggle.title = showing ? "Show password" : "Hide password";
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  errorMessage.textContent = "";
  if (!username.value.trim() || !password.value) {
    errorMessage.textContent = "Enter your username and password.";
    return;
  }
  if (setupMode && password.value.length < 5) {
    errorMessage.textContent = "Choose a password with at least 5 characters.";
    password.focus();
    return;
  }

  submitButton.disabled = true;
  submitButton.setAttribute("aria-busy", "true");
  try {
    const response = await fetch(setupMode ? "/api/auth/setup" : "/api/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username: username.value.trim(), password: password.value }),
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || "Unable to sign in.");
    window.location.assign("/");
  } catch (error) {
    errorMessage.textContent = error.message;
    password.select();
  } finally {
    submitButton.disabled = false;
    submitButton.removeAttribute("aria-busy");
  }
});