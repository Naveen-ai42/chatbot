/**
 * AI DECISION BATTLE - LOGIN & AUTHENTICATION CONTROLLER
 */
(function () {
  "use strict";

  // Mode: "login" | "register" | "reset"
  let currentMode = "login";

  // Elements
  const form = document.getElementById("auth-form");
  const usernameInput = document.getElementById("username");
  const passwordInput = document.getElementById("password");
  const submitButton = document.getElementById("submit-button");
  const submitLabel = document.getElementById("submit-label");
  const passwordFieldLabel = document.getElementById("password-field-label");
  const passwordHint = document.getElementById("password-hint");
  const formAlert = document.getElementById("form-alert");
  const formTitle = document.getElementById("form-title");
  const formDescription = document.getElementById("form-description");
  const formEyebrow = document.getElementById("form-eyebrow");
  const togglePasswordBtn = document.getElementById("toggle-password");
  const guestButton = document.getElementById("guest-button");

  // Tabs
  const tabLogin = document.getElementById("tab-login");
  const tabRegister = document.getElementById("tab-register");
  const tabReset = document.getElementById("tab-reset");

  // Quick Chips
  const chipNaveen = document.getElementById("chip-naveen");
  const chipGuest = document.getElementById("chip-guest");

  // Active Session Elements
  const activeSessionCard = document.getElementById("active-session-card");
  const activeUserName = document.getElementById("active-user-name");
  const btnSwitchUser = document.getElementById("btn-switch-user");
  const authMainPanel = document.getElementById("auth-main-panel");

  // ============================================================================
  // INITIALIZATION
  // ============================================================================
  async function init() {
    setupEventListeners();
    await checkInitialSession();
  }

  async function checkInitialSession() {
    try {
      const res = await fetch("/api/auth/status", { cache: "no-store" });
      const data = await res.json();

      if (data.authenticated) {
        // Show active session banner
        if (activeSessionCard) {
          activeSessionCard.hidden = false;
          activeSessionCard.style.display = "block";
        }
        if (activeUserName) {
          activeUserName.textContent = data.username || "Active Explorer";
        }
      } else {
        if (activeSessionCard) {
          activeSessionCard.hidden = true;
          activeSessionCard.style.display = "none";
        }
      }
    } catch {
      // Offline fallback
    }
  }

  // ============================================================================
  // TAB & MODE SWITCHING
  // ============================================================================
  function setMode(mode) {
    currentMode = mode;
    clearAlert();

    [tabLogin, tabRegister, tabReset].forEach((tab) => {
      if (tab) {
        tab.classList.remove("active");
        tab.setAttribute("aria-selected", "false");
      }
    });

    if (mode === "login") {
      tabLogin.classList.add("active");
      tabLogin.setAttribute("aria-selected", "true");
      formEyebrow.textContent = "ARENA GATEWAY";
      formTitle.textContent = "Enter Decision Arena";
      formDescription.textContent = "Launch directly as guest or sign in with your local account.";
      passwordFieldLabel.textContent = "Password";
      passwordHint.textContent = "";
      submitLabel.textContent = "Sign in to Battle Arena";
      passwordInput.autocomplete = "current-password";
      passwordInput.placeholder = "Your password";
    } else if (mode === "register") {
      tabRegister.classList.add("active");
      tabRegister.setAttribute("aria-selected", "true");
      formEyebrow.textContent = "NEW OPERATOR";
      formTitle.textContent = "Create Decision Account";
      formDescription.textContent = "Register a local account to persist battle scenarios.";
      passwordFieldLabel.textContent = "Choose Password";
      passwordHint.textContent = "Min 5 characters";
      submitLabel.textContent = "Create Account & Enter";
      passwordInput.autocomplete = "new-password";
      passwordInput.placeholder = "Create a secure password";
    } else if (mode === "reset") {
      tabReset.classList.add("active");
      tabReset.setAttribute("aria-selected", "true");
      formEyebrow.textContent = "ACCOUNT RECOVERY";
      formTitle.textContent = "Reset Account Password";
      formDescription.textContent = "Enter your username and your new password to update it.";
      passwordFieldLabel.textContent = "New Password";
      passwordHint.textContent = "Min 5 characters";
      submitLabel.textContent = "Update Password & Sign In";
      passwordInput.autocomplete = "new-password";
      passwordInput.placeholder = "Enter your new password";
    }
  }

  // ============================================================================
  // EVENT LISTENERS
  // ============================================================================
  function setupEventListeners() {
    // Mode tabs
    if (tabLogin) tabLogin.addEventListener("click", () => setMode("login"));
    if (tabRegister) tabRegister.addEventListener("click", () => setMode("register"));
    if (tabReset) tabReset.addEventListener("click", () => setMode("reset"));

    // Quick fill chips
    if (chipNaveen) {
      chipNaveen.addEventListener("click", () => {
        setMode("login");
        usernameInput.value = "naveen";
        passwordInput.value = "naveen123";
        clearAlert();
        submitButton.focus();
      });
    }

    if (chipGuest) {
      chipGuest.addEventListener("click", launchGuestAccess);
    }

    if (guestButton) {
      guestButton.addEventListener("click", launchGuestAccess);
    }

    // Switch user / sign out from active session card
    if (btnSwitchUser) {
      btnSwitchUser.addEventListener("click", async () => {
        try {
          await fetch("/api/auth/logout", { method: "POST" });
          if (activeSessionCard) {
            activeSessionCard.hidden = true;
            activeSessionCard.style.display = "none";
          }
          showAlert("Signed out successfully. Select an account or guest access below.", "success");
        } catch {
          window.location.reload();
        }
      });
    }

    // Toggle password reveal
    if (togglePasswordBtn) {
      togglePasswordBtn.addEventListener("click", () => {
        const isPassword = passwordInput.type === "password";
        passwordInput.type = isPassword ? "text" : "password";
        togglePasswordBtn.setAttribute("aria-label", isPassword ? "Hide password" : "Show password");
        togglePasswordBtn.title = isPassword ? "Hide password" : "Show password";
      });
    }

    // Form submit
    if (form) {
      form.addEventListener("submit", handleFormSubmit);
    }
  }

  // ============================================================================
  // ACTIONS
  // ============================================================================
  async function launchGuestAccess() {
    clearAlert();
    if (guestButton) guestButton.disabled = true;

    try {
      const res = await fetch("/api/auth/guest", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({}),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || "Failed to enter as guest");

      window.location.assign("/");
    } catch (err) {
      showAlert(err.message, "error");
      if (guestButton) guestButton.disabled = false;
    }
  }

  async function handleFormSubmit(e) {
    e.preventDefault();
    clearAlert();

    const username = (usernameInput.value || "").trim();
    const password = passwordInput.value || "";

    if (!username) {
      showAlert("Please enter your username.", "error");
      usernameInput.focus();
      return;
    }

    if (username.length < 3) {
      showAlert("Username must be at least 3 characters.", "error");
      usernameInput.focus();
      return;
    }

    if (!password) {
      showAlert("Please enter your password.", "error");
      passwordInput.focus();
      return;
    }

    if ((currentMode === "register" || currentMode === "reset") && password.length < 5) {
      showAlert("Password must be at least 5 characters.", "error");
      passwordInput.focus();
      return;
    }

    submitButton.disabled = true;
    submitLabel.textContent = "Authenticating...";

    try {
      let endpoint = "/api/auth/login";
      if (currentMode === "register") endpoint = "/api/auth/setup";
      if (currentMode === "reset") endpoint = "/api/auth/reset";

      const res = await fetch(endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username, password }),
      });

      const data = await res.json();

      if (!res.ok) {
        throw new Error(data.error || "Authentication failed.");
      }

      // Success -> Redirect to Decision Arena
      window.location.assign("/");
    } catch (err) {
      showAlert(err.message, "error");
      passwordInput.select();
    } finally {
      submitButton.disabled = false;
      if (currentMode === "login") submitLabel.textContent = "Sign in to Battle Arena";
      if (currentMode === "register") submitLabel.textContent = "Create Account & Enter";
      if (currentMode === "reset") submitLabel.textContent = "Update Password & Sign In";
    }
  }

  function showAlert(msg, type) {
    if (!formAlert) return;
    formAlert.textContent = msg;
    formAlert.className = `form-alert ${type}`;
    formAlert.hidden = false;
    formAlert.style.display = "block";
  }

  function clearAlert() {
    if (!formAlert) return;
    formAlert.textContent = "";
    formAlert.className = "form-alert";
    formAlert.hidden = true;
    formAlert.style.display = "none";
  }

  // Run on DOM ready
  document.addEventListener("DOMContentLoaded", init);
})();