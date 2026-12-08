/**
 * AI DECISION BATTLE - INTERACTIVE ARENA APPLICATION
 * Multi-Agent Decision Support Platform
 */

(function () {
  "use strict";

  // State
  let presets = [];
  let agents = [];
  let currentPresetId = "laptop-55k";
  let currentBattleData = null;
  let customOptions = [];
  let lastGeneratedPrompt = "";

  // Default Weights State
  let currentWeights = {
    cost: 25,
    performance: 30,
    reliability: 15,
    practical: 25,
    risk: 5,
  };

  // DOM Elements
  const presetPillBar = document.getElementById("preset-pill-bar");
  const scenarioTitle = document.getElementById("scenario-title");
  const scenarioDesc = document.getElementById("scenario-desc");
  const scenarioBudget = document.getElementById("scenario-budget");
  const scenarioCategory = document.getElementById("scenario-category");
  const statOptionsCount = document.getElementById("stat-options-count");
  const agentCardsGrid = document.getElementById("agent-cards-grid");

  // Round Navigation & Views
  const roundTabs = document.querySelectorAll(".round-tab");
  const roundViews = document.querySelectorAll(".round-view");

  const pitchesGrid = document.getElementById("pitches-grid");
  const clashesFeed = document.getElementById("clashes-feed");
  const rankedOptionsFeed = document.getElementById("ranked-options-feed");
  const verdictContainer = document.getElementById("verdict-container");

  // Tuner Sliders
  const sliderCost = document.getElementById("slider-cost");
  const sliderPerf = document.getElementById("slider-performance");
  const sliderRel = document.getElementById("slider-reliability");
  const sliderPrac = document.getElementById("slider-practical");
  const sliderRisk = document.getElementById("slider-risk");

  const labelCost = document.getElementById("label-weight-cost");
  const labelPerf = document.getElementById("label-weight-performance");
  const labelRel = document.getElementById("label-weight-reliability");
  const labelPrac = document.getElementById("label-weight-practical");
  const labelRisk = document.getElementById("label-weight-risk");
  const btnResetWeights = document.getElementById("btn-reset-weights");

  // Modals & Actions
  const btnCustomBattle = document.getElementById("btn-custom-battle");
  const btnExportReport = document.getElementById("btn-export-report");
  const btnLogout = document.getElementById("btn-logout");
  const userNameDisplay = document.getElementById("user-name-display");

  const modalCustom = document.getElementById("modal-custom-battle");
  const btnCloseModal = document.getElementById("btn-close-modal");
  const btnCancelCustom = document.getElementById("btn-cancel-custom");
  const btnAiGenerate = document.getElementById("btn-ai-generate");
  const btnAddOption = document.getElementById("btn-add-option");
  const btnLaunchBattle = document.getElementById("btn-launch-battle");
  const contenderCardsList = document.getElementById("contender-cards-list");
  const customPromptInput = document.getElementById("custom-prompt");
  const customBudgetInput = document.getElementById("custom-budget");

  const modalExport = document.getElementById("modal-export");
  const btnCloseExport = document.getElementById("btn-close-export");
  const exportMarkdownPreview = document.getElementById("export-markdown-preview");
  const btnCopyMarkdown = document.getElementById("btn-copy-markdown");
  const btnDownloadMd = document.getElementById("btn-download-md");
  const btnPrintReport = document.getElementById("btn-print-report");

  const battleLoader = document.getElementById("battle-loader");
  const loaderStatus = document.getElementById("loader-status");
  const btnSkipLoader = document.getElementById("btn-skip-loader");

  // Guide Modal & Extra Actions
  const btnHowItWorks = document.getElementById("btn-how-it-works");
  const modalGuide = document.getElementById("modal-guide");
  const btnCloseGuide = document.getElementById("btn-close-guide");
  const btnDismissGuide = document.getElementById("btn-dismiss-guide");
  const btnExportFromVerdict = document.getElementById("btn-export-from-verdict");

  // Document Analyser Elements
  const btnDocAnalyser = document.getElementById("btn-doc-analyser");
  const modalDocAnalyser = document.getElementById("modal-doc-analyser");
  const btnCloseDocAnalyser = document.getElementById("btn-close-doc-analyser");
  const btnCloseDocModal = document.getElementById("btn-close-doc-modal");
  const docDropzone = document.getElementById("doc-dropzone");
  const docFileInput = document.getElementById("doc-file-input");
  const dropzoneInner = document.getElementById("dropzone-inner");
  const filePreviewCard = document.getElementById("file-preview-card");
  const filePreviewName = document.getElementById("file-preview-name");
  const filePreviewSize = document.getElementById("file-preview-size");
  const btnRemoveFile = document.getElementById("btn-remove-file");
  const docCustomerMessage = document.getElementById("doc-customer-message");
  const btnRunAnalysis = document.getElementById("btn-run-analysis");
  const docAnalysisLoading = document.getElementById("doc-analysis-loading");
  const docLoadingText = document.getElementById("doc-loading-text");
  const docLoadingSub = document.getElementById("doc-loading-sub");
  const docResultsPanel = document.getElementById("doc-results-panel");

  let currentDocBase64 = "";
  let currentDocFilename = "";

  // Support Ticket Hub Elements
  const btnTicketHub = document.getElementById("btn-ticket-hub");
  const modalTicketHub = document.getElementById("modal-ticket-hub");
  const btnCloseTicketHub = document.getElementById("btn-close-ticket-hub");
  const btnCloseTicketModalBottom = document.getElementById("btn-close-ticket-modal-bottom");
  const ticketTranscriptInput = document.getElementById("ticket-transcript-input");
  const ticketWaitingTime = document.getElementById("ticket-waiting-time");
  const ticketCustomerTier = document.getElementById("ticket-customer-tier");
  const ticketChannel = document.getElementById("ticket-channel");
  const ticketEvidenceFiles = document.getElementById("ticket-evidence-files");
  const btnConvertTicket = document.getElementById("btn-convert-ticket");
  const btnResetTicket = document.getElementById("btn-reset-ticket");
  const btnToggleSlaControls = document.getElementById("btn-toggle-sla-controls");
  const slaManagementDrawer = document.getElementById("sla-management-drawer");
  const btnApplySlaRuntime = document.getElementById("btn-apply-sla-runtime");
  const slaP1Target = document.getElementById("sla-p1-target");
  const slaP2Target = document.getElementById("sla-p2-target");
  const slaP3Target = document.getElementById("sla-p3-target");
  const slaP4Target = document.getElementById("sla-p4-target");
  const rosterViewContainer = document.getElementById("roster-view-container");
  const ticketResultsEmpty = document.getElementById("ticket-results-empty");
  const ticketLoading = document.getElementById("ticket-loading");
  const ticketResultsDisplay = document.getElementById("ticket-results-display");

  // Comparison Matrix Toggle
  const btnViewCards = document.getElementById("btn-view-cards");
  const btnViewMatrix = document.getElementById("btn-view-matrix");
  const comparisonMatrixWrap = document.getElementById("comparison-matrix-wrap");
  const comparisonTable = document.getElementById("comparison-table");
  const toastContainer = document.getElementById("toast-container");

  // Multilingual Support Chat Modal Elements
  const btnMultilingualChat = document.getElementById("btn-multilingual-chat");
  const modalMultilingualChat = document.getElementById("modal-multilingual-chat");
  const btnCloseChatModal = document.getElementById("btn-close-chat-modal");
  const btnCloseChatModalBottom = document.getElementById("btn-close-chat-modal-bottom");
  const chatCustomerSelect = document.getElementById("chat-customer-select");
  const chatResponseLanguage = document.getElementById("chat-response-language");
  const btnApplyChatLanguage = document.getElementById("btn-apply-chat-language");
  const chatLanguageStatus = document.getElementById("chat-language-status");
  const btnResetChatSession = document.getElementById("btn-reset-chat-session");
  const simClockDisplay = document.getElementById("sim-clock-display");
  const btnSimReset = document.getElementById("btn-sim-reset");
  const chatMessagesBox = document.getElementById("chat-messages-box");
  const chatComposeForm = document.getElementById("chat-compose-form");
  const chatMessageInput = document.getElementById("chat-message-input");
  const inspSessionMeta = document.getElementById("insp-session-meta");
  const inspEntities = document.getElementById("insp-entities");
  const inspSentiment = document.getElementById("insp-sentiment");
  let simulatedOffsetMinutes = 0;
  let selectedChatLanguage = "auto";
  const chatFeedsByCustomer = {};

  // ============================================================================
  // INITIALIZATION
  // ============================================================================

  async function init() {
    setupEventListeners();
    await checkAuth();
    await loadPresetsAndAgents();
  }

  async function checkAuth() {
    try {
      const res = await fetch("/api/auth/status", { cache: "no-store" });
      const data = await res.json();
      if (!data.authenticated) {
        window.location.replace("/login");
        return;
      }
      if (userNameDisplay) {
        userNameDisplay.textContent = "Decision Analyst";
      }
    } catch {
      // Offline fallback
    }
  }

  async function loadPresetsAndAgents() {
    showLoader("Connecting to Multi-Agent Battle Engine...");
    try {
      const res = await fetch("/api/battle/presets");
      const data = await res.json();
      presets = data.presets || [];
      agents = data.agents || [];

      renderPresetPills();

      // Launch default preset (Laptop under 55k)
      const defaultPreset = presets.find((p) => p.id === currentPresetId) || presets[0];
      if (defaultPreset) {
        await launchPresetBattle(defaultPreset);
      }
    } catch (err) {
      alert("Failed to load battle presets: " + err.message);
    } finally {
      hideLoader();
    }
  }

  function renderPresetPills() {
    if (!presetPillBar) return;
    presetPillBar.innerHTML = "";
    presets.forEach((preset) => {
      const pill = document.createElement("button");
      pill.className = `preset-pill ${preset.id === currentPresetId ? "active" : ""}`;
      pill.setAttribute("role", "tab");
      pill.setAttribute("aria-selected", preset.id === currentPresetId);

      const titleLabel = preset.short_title || (preset.title.includes(":") ? preset.title.split(":")[0] : preset.title);
      pill.innerHTML = `<span>${preset.icon || "🥊"}</span> <span>${escapeHtml(titleLabel)}</span>`;

      pill.addEventListener("click", () => {
        if (preset.id !== currentPresetId) {
          currentPresetId = preset.id;
          document.querySelectorAll(".preset-pill").forEach((p) => {
            p.classList.remove("active");
            p.setAttribute("aria-selected", "false");
          });
          pill.classList.add("active");
          pill.setAttribute("aria-selected", "true");
          launchPresetBattle(preset);
        }
      });
      presetPillBar.appendChild(pill);
    });
  }

  // ============================================================================
  // RUN BATTLE
  // ============================================================================

  async function launchPresetBattle(preset) {
    showLoader(`Deploying 5 AI Agents for "${preset.title}"...`);
    currentPresetId = preset.id;

    // Set weights from preset
    if (preset.user_weights) {
      currentWeights = {
        cost: Math.round((preset.user_weights.cost || 0.25) * 100),
        performance: Math.round((preset.user_weights.performance || 0.25) * 100),
        reliability: Math.round((preset.user_weights.reliability || 0.2) * 100),
        practical: Math.round((preset.user_weights.practical || 0.2) * 100),
        risk: Math.round((preset.user_weights.risk || 0.1) * 100),
      };
      updateSliderInputs();
    }

    try {
      const payload = {
        scenario_title: preset.title,
        scenario_description: preset.description,
        budget: preset.budget,
        options: preset.options,
        weights: getNormalizedWeights(),
      };

      const res = await fetch("/api/battle/run", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });

      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.error || "Battle execution failed");
      }

      currentBattleData = await res.json();
      renderBattleArena(preset);
    } catch (err) {
      alert("Error running decision battle: " + err.message);
    } finally {
      hideLoader();
    }
  }

  function renderBattleArena(preset) {
    if (!currentBattleData) return;

    // 1. Hero Overview
    scenarioTitle.textContent = currentBattleData.scenario_title;
    scenarioDesc.textContent = currentBattleData.scenario_description;
    scenarioBudget.textContent = `Budget: ${currentBattleData.budget}`;
    scenarioCategory.textContent = (preset && preset.category) || "Decision Battle";
    statOptionsCount.textContent = (currentBattleData.options || []).length;

    // 2. Agents Roster
    renderAgentRoster();

    // 3. Round 1: Pitches
    renderPitches();

    // 4. Round 2: Clashes
    renderClashes();

    // 5. Round 3: Multi-Criteria Scoreboard
    renderScoreboard();

    // 6. Round 4: Grand Arbiter Verdict
    renderVerdict();
  }

  // ============================================================================
  // RENDERING SECTIONS
  // ============================================================================

  function renderAgentRoster() {
    if (!agentCardsGrid) return;
    agentCardsGrid.innerHTML = "";
    agents.forEach((agent) => {
      const pitch = (currentBattleData.agent_pitches || []).find((p) => p.agent_id === agent.id);
      const favName = pitch ? pitch.favorite_option_name : "Analyzing...";

      const card = document.createElement("div");
      card.className = "agent-card";
      card.style.borderTop = `3px solid ${agent.theme_color}`;
      card.style.cursor = "pointer";
      card.title = `Click to see ${agent.name}'s argument in Round 1`;

      card.innerHTML = `
        <div class="agent-card-top">
          <div class="agent-avatar" style="border-color: ${agent.theme_color}40">${agent.avatar}</div>
          <div class="agent-names">
            <span class="agent-name">${escapeHtml(agent.name)}</span>
            <span class="agent-title">${escapeHtml(agent.title)}</span>
          </div>
        </div>
        <p class="agent-motto">"${escapeHtml(agent.motto)}"</p>
        <div class="agent-stance-pill" title="Champion: ${escapeHtml(favName)}">
          <span class="stance-dot" style="background: ${agent.theme_color}"></span>
          <span>Champion: <strong>${escapeHtml(favName)}</strong></span>
        </div>
      `;

      card.addEventListener("click", () => {
        switchRound(1);
        const pitchCard = document.getElementById(`pitch-card-${agent.id}`);
        if (pitchCard) {
          pitchCard.scrollIntoView({ behavior: "smooth", block: "center" });
          pitchCard.style.outline = `2px solid ${agent.theme_color}`;
          setTimeout(() => (pitchCard.style.outline = ""), 2000);
        }
      });
      agentCardsGrid.appendChild(card);
    });
  }

  function renderPitches() {
    if (!pitchesGrid) return;
    pitchesGrid.innerHTML = "";
    (currentBattleData.agent_pitches || []).forEach((pitch) => {
      const card = document.createElement("div");
      card.className = "pitch-card";
      card.id = `pitch-card-${pitch.agent_id}`;
      card.style.borderLeftColor = pitch.theme_color;

      const metricsHtml = (pitch.highlighted_metrics || [])
        .map((m) => `<span class="metric-pill">${escapeHtml(m)}</span>`)
        .join("");

      const miniRanksHtml = (pitch.rankings || [])
        .slice(0, 3)
        .map(
          (r, idx) => `
          <div class="mini-ranking-row">
            <span class="mini-rank-name">#${idx + 1} ${escapeHtml(r.option_name)}</span>
            <span class="mini-rank-score">${r.score}/100</span>
          </div>
        `
        )
        .join("");

      card.innerHTML = `
        <div class="pitch-header">
          <div class="pitch-agent-info">
            <span class="pitch-avatar">${pitch.agent_avatar}</span>
            <span class="pitch-agent-name">${escapeHtml(pitch.agent_name)}</span>
          </div>
          <span class="pitch-champ-badge" style="border-color: ${pitch.theme_color}60; color: ${pitch.theme_color}">
            🏆 Pick: ${escapeHtml(pitch.favorite_option_name)}
          </span>
        </div>
        <div class="pitch-headline">${escapeHtml(pitch.stance_headline)}</div>
        <div class="pitch-body">${formatMarkdownBold(pitch.argument)}</div>
        <div class="pitch-metrics-row">${metricsHtml}</div>
        <div class="pitch-rankings-box">
          <span class="pitch-rank-title">Agent's Top 3 Rankings</span>
          ${miniRanksHtml}
        </div>
      `;
      pitchesGrid.appendChild(card);
    });
  }

  function renderClashes() {
    if (!clashesFeed) return;
    clashesFeed.innerHTML = "";
    const rebuttals = currentBattleData.clash_rebuttals || [];
    if (rebuttals.length === 0) {
      clashesFeed.innerHTML = `<p style="color: var(--text-muted); padding: 10px;">No clashes recorded.</p>`;
      return;
    }

    rebuttals.forEach((clash) => {
      const card = document.createElement("div");
      card.className = "clash-card";

      card.innerHTML = `
        <div class="clash-top">
          <div class="clash-participants">
            <span class="participant-name">${escapeHtml(clash.challenger_name)}</span>
            <span class="vs-badge">CLASHES WITH</span>
            <span class="participant-name">${escapeHtml(clash.target_name)}</span>
          </div>
          <span class="clash-topic-chip">⚔️ ${escapeHtml(clash.clash_topic)}</span>
        </div>
        <div class="clash-target-alert">
          Critique of <strong>${escapeHtml(clash.target_option_name)}</strong>:
        </div>
        <div class="clash-quote">
          "${escapeHtml(clash.critique)}"
        </div>
        <div class="clash-verdict-line">
          <span class="clash-verdict-label">Referee Synthesis:</span>
          <span>${escapeHtml(clash.verdict)}</span>
        </div>
      `;
      clashesFeed.appendChild(card);
    });
  }

  function renderScoreboard() {
    if (!rankedOptionsFeed) return;
    rankedOptionsFeed.innerHTML = "";
    const scores = getClientRecalculatedScores();

    scores.forEach((item, index) => {
      const rank = index + 1;
      const medal = rank === 1 ? "🥇" : rank === 2 ? "🥈" : rank === 3 ? "🥉" : "🎖️";

      const card = document.createElement("div");
      card.className = `ranked-contender-card ${rank === 1 ? "rank-1" : ""}`;

      card.innerHTML = `
        <div class="rank-badge-box">
          <span class="rank-medal">${medal}</span>
          <span class="rank-number">RANK #${rank}</span>
        </div>

        <div class="contender-info-col">
          <div class="contender-title-row">
            <span class="contender-name">${escapeHtml(item.name)}</span>
            <span class="contender-price">${escapeHtml(item.price)}</span>
          </div>
          <div class="contender-tagline">${escapeHtml(item.tagline)}</div>

          <div class="dimension-meters-row">
            <div class="dimension-bar-item">
              <div class="dim-label"><span>Cost</span><span>${item.cost_score}</span></div>
              <div class="dim-progress-track">
                <div class="dim-progress-fill" style="width: ${item.cost_score}%; background: var(--agent-pennywise)"></div>
              </div>
            </div>

            <div class="dimension-bar-item">
              <div class="dim-label"><span>Power</span><span>${item.performance_score}</span></div>
              <div class="dim-progress-track">
                <div class="dim-progress-fill" style="width: ${item.performance_score}%; background: var(--agent-turbomax)"></div>
              </div>
            </div>

            <div class="dimension-bar-item">
              <div class="dim-label"><span>Build</span><span>${item.reliability_score}</span></div>
              <div class="dim-progress-track">
                <div class="dim-progress-fill" style="width: ${item.reliability_score}%; background: var(--agent-aegis)"></div>
              </div>
            </div>

            <div class="dimension-bar-item">
              <div class="dim-label"><span>UX</span><span>${item.practical_score}</span></div>
              <div class="dim-progress-track">
                <div class="dim-progress-fill" style="width: ${item.practical_score}%; background: var(--agent-harmony)"></div>
              </div>
            </div>

            <div class="dimension-bar-item">
              <div class="dim-label"><span>Safety</span><span>${item.risk_score}</span></div>
              <div class="dim-progress-track">
                <div class="dim-progress-fill" style="width: ${item.risk_score}%; background: #38bdf8"></div>
              </div>
            </div>
          </div>
        </div>

        <div class="contender-score-col">
          <span class="score-display-num">${item.composite_score}</span>
          <span class="score-display-label">Weighted Score</span>
        </div>
      `;
      rankedOptionsFeed.appendChild(card);
    });

    renderComparisonMatrix(scores);
  }

  function renderComparisonMatrix(scores) {
    if (!comparisonTable || !currentBattleData) return;
    const items = scores || getClientRecalculatedScores();

    let html = `
      <thead>
        <tr>
          <th>Contender</th>
          <th>Price</th>
          <th>Rank / Score</th>
          <th>Cost</th>
          <th>Power</th>
          <th>Durability</th>
          <th>Ergonomics</th>
          <th>Risk</th>
        </tr>
      </thead>
      <tbody>
    `;

    items.forEach((item, idx) => {
      const isTop = idx === 0;
      html += `
        <tr>
          <td>
            <span class="matrix-contender-name">${escapeHtml(item.name)}</span>
            <small style="color: var(--text-dim);">${escapeHtml(item.tagline || "")}</small>
          </td>
          <td><span class="matrix-price">${escapeHtml(item.price)}</span></td>
          <td>
            <span class="matrix-score-pill ${isTop ? "top" : ""}">${isTop ? "🥇 " : ""}#${idx + 1} (${item.composite_score})</span>
          </td>
          <td>${item.cost_score}/100</td>
          <td>${item.performance_score}/100</td>
          <td>${item.reliability_score}/100</td>
          <td>${item.practical_score}/100</td>
          <td>${item.risk_score}/100</td>
        </tr>
      `;
    });

    html += "</tbody>";
    comparisonTable.innerHTML = html;
  }

  function renderVerdict() {
    if (!verdictContainer || !currentBattleData) return;
    const v = currentBattleData.arbiter_verdict;
    if (!v) return;

    // Pull current dynamic top 2 based on live user sliders
    const currentRanking = getClientRecalculatedScores();
    const dynamicWinner = currentRanking[0] || null;
    const dynamicRunnerUp = currentRanking[1] || null;

    const winnerName = dynamicWinner ? dynamicWinner.name : v.winner_option_name;
    const winnerScore = dynamicWinner ? dynamicWinner.composite_score : v.winner_score;
    const runnerName = dynamicRunnerUp ? dynamicRunnerUp.name : v.best_alternative_name;

    let summaryText = v.verdict_summary || "";
    if (dynamicWinner && dynamicWinner.name !== v.winner_option_name) {
      summaryText = `Based on your adjusted decision criteria weights, **${dynamicWinner.name}** emerges as the leading recommendation with a composite score of ${winnerScore}/100. It best aligns with your prioritized trade-offs for this dilemma.`;
    }

    verdictContainer.innerHTML = `
      <!-- Winner Showcase -->
      <div class="winner-champion-card">
        <div class="winner-info-side">
          <div class="winner-kicker">
            <span>🏆</span> GRAND ARBITER TOP RECOMMENDATION
          </div>
          <h2 class="winner-name-title">${escapeHtml(winnerName)}</h2>
          <p class="winner-summary-text">${formatMarkdownBold(summaryText)}</p>

          <div class="winner-pillars-list">
            ${(v.key_reasons || [])
              .map(
                (r) => `
                <div class="pillar-item">
                  <span class="pillar-bullet">✓</span>
                  <span>${escapeHtml(r)}</span>
                </div>
              `
              )
              .join("")}
          </div>
        </div>

        <div class="winner-score-side">
          <span class="big-winner-score">${winnerScore}</span>
          <span class="confidence-tag">${escapeHtml(v.confidence_level)}</span>
        </div>
      </div>

      <!-- Strategic Alternatives & Tradeoffs -->
      <div class="verdict-grid-row">
        <div class="verdict-subcard">
          <div class="subcard-title">
            <span>💡</span> Best Alternative (Runner-Up)
          </div>
          <div style="font-size: 15px; font-weight: 800; color: #fff; margin-bottom: 6px;">
            ${escapeHtml(runnerName)}
          </div>
          <p style="font-size: 13px; color: var(--text-muted); line-height: 1.5;">
            ${escapeHtml(v.alternative_condition)}
          </p>
        </div>

        <div class="verdict-subcard">
          <div class="subcard-title">
            <span>⚖️</span> Strategic Trade-Off Ledger
          </div>
          ${(v.trade_off_analysis || [])
            .map(
              (t) => `
              <div class="tradeoff-row">
                <span class="tradeoff-dim">${escapeHtml(t.dimension)}:</span>
                <span class="tradeoff-text">${escapeHtml(t.detail)}</span>
              </div>
            `
            )
            .join("")}
        </div>
      </div>

      <!-- Who Should Buy What -->
      <div class="verdict-subcard">
        <div class="subcard-title">
          <span>👥</span> Tailored Recommendations: Who Should Pick What
        </div>
        <div class="personas-grid">
          ${(v.who_should_pick_what || [])
            .map(
              (p) => `
              <div class="persona-card">
                <div class="persona-title">${escapeHtml(p.persona)}</div>
                <div class="persona-rec">${escapeHtml(p.recommendation)}</div>
                <div class="persona-desc">${escapeHtml(p.why)}</div>
              </div>
            `
            )
            .join("")}
        </div>
      </div>
    `;
  }

  // ============================================================================
  // CLIENT-SIDE REAL-TIME RECALCULATION
  // ============================================================================

  function getNormalizedWeights() {
    const raw = { ...currentWeights };
    const total = Object.values(raw).reduce((a, b) => a + b, 0) || 100;
    return {
      cost: Number((raw.cost / total).toFixed(4)),
      performance: Number((raw.performance / total).toFixed(4)),
      reliability: Number((raw.reliability / total).toFixed(4)),
      practical: Number((raw.practical / total).toFixed(4)),
      risk: Number((raw.risk / total).toFixed(4)),
    };
  }

  function getClientRecalculatedScores() {
    if (!currentBattleData || !currentBattleData.options) return [];

    const norm = getNormalizedWeights();
    const scored = currentBattleData.options.map((opt) => {
      const composite =
        opt.cost_score * norm.cost +
        opt.performance_score * norm.performance +
        opt.reliability_score * norm.reliability +
        opt.practical_score * norm.practical +
        opt.risk_score * norm.risk;

      return {
        ...opt,
        composite_score: Number(composite.toFixed(2)),
      };
    });

    scored.sort((a, b) => b.composite_score - a.composite_score);
    return scored;
  }

  function handleWeightSliderChange() {
    currentWeights.cost = parseInt(sliderCost.value, 10);
    currentWeights.performance = parseInt(sliderPerf.value, 10);
    currentWeights.reliability = parseInt(sliderRel.value, 10);
    currentWeights.practical = parseInt(sliderPrac.value, 10);
    currentWeights.risk = parseInt(sliderRisk.value, 10);

    labelCost.textContent = `${currentWeights.cost}%`;
    labelPerf.textContent = `${currentWeights.performance}%`;
    labelRel.textContent = `${currentWeights.reliability}%`;
    labelPrac.textContent = `${currentWeights.practical}%`;
    labelRisk.textContent = `${currentWeights.risk}%`;

    // Instantly re-render scoreboard & verdict in real-time
    renderScoreboard();
    renderVerdict();
  }

  function updateSliderInputs() {
    if (!sliderCost) return;
    sliderCost.value = currentWeights.cost;
    sliderPerf.value = currentWeights.performance;
    sliderRel.value = currentWeights.reliability;
    sliderPrac.value = currentWeights.practical;
    sliderRisk.value = currentWeights.risk;

    labelCost.textContent = `${currentWeights.cost}%`;
    labelPerf.textContent = `${currentWeights.performance}%`;
    labelRel.textContent = `${currentWeights.reliability}%`;
    labelPrac.textContent = `${currentWeights.practical}%`;
    labelRisk.textContent = `${currentWeights.risk}%`;
  }

  // ============================================================================
  // CUSTOM BATTLE MODAL & AI GENERATOR
  // ============================================================================

  function openCustomBattleModal() {
    if (!modalCustom) return;
    modalCustom.classList.add("active");
    modalCustom.removeAttribute("hidden");
    modalCustom.style.setProperty("display", "flex", "important");
    if (customPromptInput) customPromptInput.focus();
    renderContenderEditCards();
  }

  function closeCustomBattleModal() {
    if (!modalCustom) return;
    modalCustom.classList.remove("active");
    modalCustom.setAttribute("hidden", "true");
    modalCustom.style.setProperty("display", "none", "important");
  }

  function renderContenderEditCards() {
    if (!contenderCardsList) return;
    contenderCardsList.innerHTML = "";

    if (!customOptions || customOptions.length === 0) {
      contenderCardsList.innerHTML = `
        <div style="text-align: center; padding: 22px 14px; color: var(--text-muted); font-size: 13px; border: 1px dashed rgba(255,255,255,0.15); border-radius: 8px;">
          <div style="font-size: 22px; margin-bottom: 6px;">✨</div>
          <div style="font-weight: 600; color: #fff;">Enter your decision above</div>
          <div style="font-size: 12px; margin-top: 4px; color: var(--text-dim);">e.g. <em>"Electric car vs Petrol car"</em>, <em>"React vs Angular vs Vue"</em>, or <em>"Python vs Go"</em></div>
          <div style="font-size: 11px; color: var(--text-dim); margin-top: 6px;">Click <strong>Auto-Generate Contenders</strong> to preview contenders, or click <strong>Enter Battle Arena</strong> to simulate immediately!</div>
        </div>
      `;
      return;
    }

    customOptions.forEach((opt, idx) => {
      const card = document.createElement("div");
      card.className = "contender-edit-card";

      card.innerHTML = `
        <div class="edit-card-top">
          <input type="text" class="edit-name flex-1" placeholder="Contender Name" value="${escapeHtml(opt.name || "")}">
          <input type="text" class="edit-price" style="width: 140px;" placeholder="Price / Cost" value="${escapeHtml(opt.price || "")}">
          <button type="button" class="btn-remove-opt" style="color: #ef4444; font-size: 16px; padding: 0 4px;" title="Remove">&times;</button>
        </div>
        <input type="text" class="edit-tagline" placeholder="Tagline or key advantage" value="${escapeHtml(opt.tagline || "")}">
      `;

      // Event bindings
      const inputName = card.querySelector(".edit-name");
      const inputPrice = card.querySelector(".edit-price");
      const inputTagline = card.querySelector(".edit-tagline");
      const btnRemove = card.querySelector(".btn-remove-opt");

      inputName.addEventListener("input", (e) => (opt.name = e.target.value));
      inputPrice.addEventListener("input", (e) => (opt.price = e.target.value));
      inputTagline.addEventListener("input", (e) => (opt.tagline = e.target.value));
      btnRemove.addEventListener("click", () => {
        if (customOptions.length <= 2) {
          alert("A battle requires at least 2 contenders!");
          return;
        }
        customOptions.splice(idx, 1);
        renderContenderEditCards();
      });

      contenderCardsList.appendChild(card);
    });
  }

  async function autoGenerateWithOptions() {
    const prompt = customPromptInput.value.trim();
    const budget = customBudgetInput.value.trim();

    if (!prompt) {
      alert("Please enter a decision question first (e.g. 'Electric car vs Petrol car' or 'React vs Angular')");
      customPromptInput.focus();
      return;
    }

    btnAiGenerate.disabled = true;
    btnAiGenerate.textContent = "🤖 Generating with AI...";

    try {
      const res = await fetch("/api/battle/generate-options", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ prompt, budget }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || "Generation failed");

      if (data.title) customPromptInput.value = data.title;
      if (data.budget) customBudgetInput.value = data.budget;
      if (data.options && data.options.length > 0) {
        customOptions = data.options;
        renderContenderEditCards();
      }
      if (data.weights) {
        currentWeights = {
          cost: Math.round((data.weights.cost || 0.25) * 100),
          performance: Math.round((data.weights.performance || 0.25) * 100),
          reliability: Math.round((data.weights.reliability || 0.20) * 100),
          practical: Math.round((data.weights.practical || 0.20) * 100),
          risk: Math.round((data.weights.risk || 0.10) * 100),
        };
        updateSliderInputs();
      }
      lastGeneratedPrompt = prompt;
    } catch (err) {
      alert("Auto-generate error: " + err.message);
    } finally {
      btnAiGenerate.disabled = false;
      btnAiGenerate.innerHTML = "<span>🤖</span> Auto-Generate Options with AI";
    }
  }

  async function launchCustomBattle() {
    let title = customPromptInput.value.trim();
    if (!title) {
      alert("Please enter a decision question first (e.g. 'Electric car vs Petrol car' or 'React vs Angular')");
      customPromptInput.focus();
      return;
    }

    const budget = customBudgetInput.value.trim() || "Flexible / Best Value";

    // Detect if we need to auto-generate contenders for this prompt
    const isPlaceholder = customOptions.length === 2 && customOptions[0].name === "Option Alpha";
    const needsGeneration = customOptions.length < 2 || isPlaceholder || (lastGeneratedPrompt && lastGeneratedPrompt !== title);

    if (needsGeneration) {
      showLoader(`Synthesizing contenders for "${title}"...`);
      try {
        const genRes = await fetch("/api/battle/generate-options", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ prompt: title, budget }),
        });
        const genData = await genRes.json();
        if (genRes.ok && genData.options && genData.options.length >= 2) {
          customOptions = genData.options;
          if (genData.title) title = genData.title;
          if (genData.weights) {
            currentWeights = {
              cost: Math.round((genData.weights.cost || 0.25) * 100),
              performance: Math.round((genData.weights.performance || 0.25) * 100),
              reliability: Math.round((genData.weights.reliability || 0.20) * 100),
              practical: Math.round((genData.weights.practical || 0.20) * 100),
              risk: Math.round((genData.weights.risk || 0.10) * 100),
            };
            updateSliderInputs();
          }
          lastGeneratedPrompt = title;
        }
      } catch (err) {
        console.warn("Auto-generate pre-flight notice:", err);
      }
    }

    if (customOptions.length < 2) {
      alert("Please configure at least 2 contenders to battle!");
      hideLoader();
      return;
    }

    closeCustomBattleModal();
    showLoader(`Simulating 5-Agent Arena for "${title}"...`);

    try {
      const payload = {
        scenario_title: title,
        scenario_description: `Multi-agent decision evaluation for "${title}" under constraint: ${budget}.`,
        budget: budget,
        options: customOptions,
        weights: getNormalizedWeights(),
      };

      const res = await fetch("/api/battle/run", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });

      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.error || "Execution error");
      }

      currentBattleData = await res.json();
      currentPresetId = "custom";
      document.querySelectorAll(".preset-pill").forEach((p) => {
        p.classList.remove("active");
        p.setAttribute("aria-selected", "false");
      });
      renderBattleArena({ category: "Custom Dilemma" });
    } catch (err) {
      alert("Error: " + err.message);
    } finally {
      hideLoader();
    }
  }

  // ============================================================================
  // EXPORT BRIEF MODAL
  // ============================================================================

  async function openExportModal() {
    if (!currentBattleData || !modalExport) return;
    modalExport.classList.add("active");
    modalExport.removeAttribute("hidden");
    modalExport.style.setProperty("display", "flex", "important");
    exportMarkdownPreview.textContent = "Generating decision report...";

    try {
      const res = await fetch("/api/battle/export", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ battle: currentBattleData }),
      });
      const data = await res.json();
      exportMarkdownPreview.textContent = data.markdown || "No report generated.";
    } catch (err) {
      exportMarkdownPreview.textContent = "Error generating report: " + err.message;
    }
  }

  function closeExportModal() {
    if (modalExport) {
      modalExport.classList.remove("active");
      modalExport.setAttribute("hidden", "true");
      modalExport.style.setProperty("display", "none", "important");
    }
  }

  function copyMarkdownToClipboard() {
    const text = exportMarkdownPreview.textContent;
    navigator.clipboard.writeText(text).then(() => {
      const orig = btnCopyMarkdown.textContent;
      btnCopyMarkdown.textContent = "✅ Copied!";
      setTimeout(() => (btnCopyMarkdown.textContent = orig), 2000);
    });
  }

  function downloadMarkdownFile() {
    const text = exportMarkdownPreview.textContent;
    const blob = new Blob([text], { type: "text/markdown;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `decision-battle-report-${Date.now()}.md`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  }

  // ============================================================================
  // EVENT LISTENERS & NAVIGATION
  // ============================================================================

  function switchRound(roundNum) {
    const num = String(roundNum);
    roundTabs.forEach((t) => {
      const match = t.getAttribute("data-round") === num;
      t.classList.toggle("active", match);
      t.setAttribute("aria-selected", match ? "true" : "false");
    });

    roundViews.forEach((v) => {
      const match = v.id === `view-round-${num}`;
      v.classList.toggle("active", match);
      v.hidden = !match;
      v.style.display = match ? "flex" : "none";
    });

    const stageCard = document.querySelector(".battle-stage-card");
    if (stageCard) stageCard.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  function applyProfilePreset(profile) {
    const profiles = {
      balanced: { cost: 25, performance: 25, reliability: 20, practical: 20, risk: 10 },
      budget: { cost: 45, performance: 20, reliability: 15, practical: 15, risk: 5 },
      performance: { cost: 15, performance: 45, reliability: 15, practical: 20, risk: 5 },
      reliability: { cost: 15, performance: 20, reliability: 40, practical: 20, risk: 5 },
      ux: { cost: 20, performance: 20, reliability: 15, practical: 40, risk: 5 },
    };

    const target = profiles[profile];
    if (!target) return;
    currentWeights = { ...target };

    document.querySelectorAll(".profile-chip").forEach((chip) => {
      chip.classList.toggle("active", chip.getAttribute("data-profile") === profile);
    });

    updateSliderInputs();
    renderScoreboard();
    renderVerdict();
    showToast(`Priorities switched to ${profile.toUpperCase()} profile! ✨`);
  }

  function showToast(msg) {
    if (!toastContainer) return;
    const toast = document.createElement("div");
    toast.className = "toast-message";
    toast.innerHTML = `<span>🥊</span> <span>${escapeHtml(msg)}</span>`;
    toastContainer.appendChild(toast);
    setTimeout(() => {
      toast.style.opacity = "0";
      toast.style.transform = "translateY(10px)";
      setTimeout(() => toast.remove(), 300);
    }, 2400);
  }

  function openGuideModal() {
    if (!modalGuide) return;
    modalGuide.classList.add("active");
    modalGuide.removeAttribute("hidden");
    modalGuide.style.setProperty("display", "flex", "important");
  }

  function closeGuideModal() {
    if (!modalGuide) return;
    modalGuide.classList.remove("active");
    modalGuide.setAttribute("hidden", "true");
    modalGuide.style.setProperty("display", "none", "important");
  }

  function setupEventListeners() {
    // Round Tabs Navigation
    roundTabs.forEach((tab) => {
      tab.addEventListener("click", () => {
        const roundNum = tab.getAttribute("data-round");
        switchRound(roundNum);
      });
    });

    // Step Next / Prev Buttons
    document.querySelectorAll(".btn-step-next, .btn-step-prev").forEach((btn) => {
      btn.addEventListener("click", () => {
        const targetRound = btn.getAttribute("data-goto");
        if (targetRound) switchRound(targetRound);
      });
    });

    // Priority Profile Chips
    document.querySelectorAll(".profile-chip").forEach((chip) => {
      chip.addEventListener("click", () => {
        const profile = chip.getAttribute("data-profile");
        applyProfilePreset(profile);
      });
    });

    // Scoreboard View Toggle (Podium Cards vs Matrix Table)
    if (btnViewCards && btnViewMatrix) {
      btnViewCards.addEventListener("click", () => {
        btnViewCards.classList.add("active");
        btnViewMatrix.classList.remove("active");
        if (rankedOptionsFeed) { rankedOptionsFeed.hidden = false; rankedOptionsFeed.style.display = "flex"; }
        if (comparisonMatrixWrap) { comparisonMatrixWrap.hidden = true; comparisonMatrixWrap.style.display = "none"; }
      });

      btnViewMatrix.addEventListener("click", () => {
        btnViewMatrix.classList.add("active");
        btnViewCards.classList.remove("active");
        if (rankedOptionsFeed) { rankedOptionsFeed.hidden = true; rankedOptionsFeed.style.display = "none"; }
        if (comparisonMatrixWrap) { comparisonMatrixWrap.hidden = false; comparisonMatrixWrap.style.display = "block"; }
      });
    }

    // Guide Modal
    if (btnHowItWorks) btnHowItWorks.addEventListener("click", openGuideModal);
    if (btnCloseGuide) btnCloseGuide.addEventListener("click", closeGuideModal);
    if (btnDismissGuide) btnDismissGuide.addEventListener("click", closeGuideModal);
    if (btnExportFromVerdict) btnExportFromVerdict.addEventListener("click", openExportModal);

    // Slider inputs
    if (sliderCost) {
      [sliderCost, sliderPerf, sliderRel, sliderPrac, sliderRisk].forEach((slider) => {
        slider.addEventListener("input", handleWeightSliderChange);
      });
    }

    // Reset Weights
    if (btnResetWeights) {
      btnResetWeights.addEventListener("click", () => {
        const activePreset = presets.find((p) => p.id === currentPresetId);
        if (activePreset && activePreset.user_weights) {
          currentWeights = {
            cost: Math.round((activePreset.user_weights.cost || 0.25) * 100),
            performance: Math.round((activePreset.user_weights.performance || 0.25) * 100),
            reliability: Math.round((activePreset.user_weights.reliability || 0.2) * 100),
            practical: Math.round((activePreset.user_weights.practical || 0.2) * 100),
            risk: Math.round((activePreset.user_weights.risk || 0.1) * 100),
          };
        } else {
          currentWeights = { cost: 25, performance: 30, reliability: 15, practical: 25, risk: 5 };
        }
        updateSliderInputs();
        renderScoreboard();
        renderVerdict();
      });
    }

    // Modal Custom Battle
    if (btnCustomBattle) btnCustomBattle.addEventListener("click", openCustomBattleModal);
    if (btnCloseModal) btnCloseModal.addEventListener("click", closeCustomBattleModal);
    if (btnCancelCustom) btnCancelCustom.addEventListener("click", closeCustomBattleModal);
    if (btnAiGenerate) btnAiGenerate.addEventListener("click", autoGenerateWithOptions);
    if (btnLaunchBattle) btnLaunchBattle.addEventListener("click", launchCustomBattle);

    if (btnAddOption) {
      btnAddOption.addEventListener("click", () => {
        customOptions.push({
          name: `Option ${String.fromCharCode(65 + customOptions.length)}`,
          price: "Estimate",
          tagline: "Candidate option",
          cost_score: 75,
          performance_score: 75,
          reliability_score: 75,
          practical_score: 75,
          risk_score: 75,
        });
        renderContenderEditCards();
      });
    }

    // Export Modal
    if (btnExportReport) btnExportReport.addEventListener("click", openExportModal);
    if (btnCloseExport) btnCloseExport.addEventListener("click", closeExportModal);
    if (btnCopyMarkdown) btnCopyMarkdown.addEventListener("click", copyMarkdownToClipboard);
    if (btnDownloadMd) btnDownloadMd.addEventListener("click", downloadMarkdownFile);
    if (btnPrintReport) btnPrintReport.addEventListener("click", () => window.print());

    // Loader skip & keyboard escape
    if (btnSkipLoader) {
      btnSkipLoader.addEventListener("click", hideLoader);
    }
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        hideLoader();
        closeCustomBattleModal();
        closeExportModal();
        closeDocAnalyserModal();
        closeTicketHubModal();
        closeMultilingualChatModal();
      }
    });

    // Multilingual Support Chat Bindings
    if (btnMultilingualChat) btnMultilingualChat.addEventListener("click", openMultilingualChatModal);
    if (btnCloseChatModal) btnCloseChatModal.addEventListener("click", closeMultilingualChatModal);
    if (btnCloseChatModalBottom) btnCloseChatModalBottom.addEventListener("click", closeMultilingualChatModal);
    if (chatComposeForm) {
      chatComposeForm.addEventListener("submit", (e) => {
        e.preventDefault();
        sendMultilingualChatMessage();
      });
    }
    if (chatCustomerSelect) {
      chatCustomerSelect.addEventListener("change", () => {
        renderChatFeedForCustomer(chatCustomerSelect.value);
        refreshChatSessionInspector();
      });
    }
    if (btnApplyChatLanguage && chatResponseLanguage) {
      btnApplyChatLanguage.addEventListener("click", () => {
        selectedChatLanguage = chatResponseLanguage.value;
        const selectedLabel = chatResponseLanguage.options[chatResponseLanguage.selectedIndex].textContent;
        if (chatLanguageStatus) {
          chatLanguageStatus.textContent = selectedChatLanguage === "auto"
            ? "Auto-detect is on"
            : `Replies: ${selectedLabel}`;
        }
        showToast(selectedChatLanguage === "auto"
          ? "Chat language set to auto-detect"
          : `Chat replies will use ${selectedLabel}`);
      });
    }
    if (btnResetChatSession) {
      btnResetChatSession.addEventListener("click", async () => {
        const cust = chatCustomerSelect ? chatCustomerSelect.value : "customer_alice";
        await fetch("/api/chat/session/reset", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ customer_id: cust }),
        });
        chatFeedsByCustomer[cust] = [];
        renderChatFeedForCustomer(cust);
        await refreshChatSessionInspector();
        showToast("Session reset for " + cust);
      });
    }
    document.querySelectorAll(".btn-sim-jump").forEach((btn) => {
      btn.addEventListener("click", () => {
        const mins = Number(btn.getAttribute("data-minutes") || "0");
        simulatedOffsetMinutes += mins;
        updateSimClockDisplay();
        refreshChatSessionInspector();
      });
    });
    if (btnSimReset) {
      btnSimReset.addEventListener("click", () => {
        simulatedOffsetMinutes = 0;
        updateSimClockDisplay();
        refreshChatSessionInspector();
      });
    }
    document.querySelectorAll(".btn-chat-sample").forEach((btn) => {
      btn.addEventListener("click", () => {
        if (chatMessageInput) {
          chatMessageInput.value = btn.getAttribute("data-msg") || "";
          sendMultilingualChatMessage();
        }
      });
    });

    // Support Ticket Hub Bindings
    if (btnTicketHub) btnTicketHub.addEventListener("click", openTicketHubModal);
    if (btnCloseTicketHub) btnCloseTicketHub.addEventListener("click", closeTicketHubModal);
    if (btnCloseTicketModalBottom) btnCloseTicketModalBottom.addEventListener("click", closeTicketHubModal);
    if (btnConvertTicket) btnConvertTicket.addEventListener("click", convertConversationToTicket);
    if (btnResetTicket) btnResetTicket.addEventListener("click", resetTicketForm);
    if (btnToggleSlaControls) {
      btnToggleSlaControls.addEventListener("click", () => {
        if (!slaManagementDrawer) return;
        const isHidden = slaManagementDrawer.style.display === "none";
        slaManagementDrawer.style.display = isHidden ? "flex" : "none";
        if (isHidden) loadAgentRoster();
      });
    }
    if (btnApplySlaRuntime) btnApplySlaRuntime.addEventListener("click", applyRuntimeSlaUpdate);

    // Preset scenarios
    document.querySelectorAll(".btn-preset-scenario").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll(".btn-preset-scenario").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        const scenario = btn.getAttribute("data-preset");
        loadTicketPresetScenario(scenario);
      });
    });

    // Document Analyser Modal Bindings
    if (btnDocAnalyser) btnDocAnalyser.addEventListener("click", openDocAnalyserModal);
    if (btnCloseDocAnalyser) btnCloseDocAnalyser.addEventListener("click", closeDocAnalyserModal);
    if (btnCloseDocModal) btnCloseDocModal.addEventListener("click", closeDocAnalyserModal);

    if (docDropzone && docFileInput) {
      docDropzone.addEventListener("click", (e) => {
        if (e.target !== btnRemoveFile && !btnRemoveFile.contains(e.target)) {
          docFileInput.click();
        }
      });

      docFileInput.addEventListener("change", (e) => {
        const file = e.target.files && e.target.files[0];
        if (file) handleDocFileSelect(file);
      });

      docDropzone.addEventListener("dragover", (e) => {
        e.preventDefault();
        docDropzone.classList.add("drag-over");
      });

      docDropzone.addEventListener("dragleave", () => {
        docDropzone.classList.remove("drag-over");
      });

      docDropzone.addEventListener("drop", (e) => {
        e.preventDefault();
        docDropzone.classList.remove("drag-over");
        const file = e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files[0];
        if (file) handleDocFileSelect(file);
      });
    }

    if (btnRemoveFile) {
      btnRemoveFile.addEventListener("click", (e) => {
        e.stopPropagation();
        currentDocBase64 = "";
        currentDocFilename = "";
        if (docFileInput) docFileInput.value = "";
        if (filePreviewCard) filePreviewCard.style.display = "none";
        if (dropzoneInner) dropzoneInner.style.display = "flex";
      });
    }

    if (btnRunAnalysis) {
      btnRunAnalysis.addEventListener("click", runDocumentAnalysis);
    }

    // Logout
    if (btnLogout) {
      btnLogout.addEventListener("click", async () => {
        await fetch("/api/auth/logout", { method: "POST" });
        window.location.assign("/login");
      });
    }
  }

  // ============================================================================
  // UTILITIES
  // ============================================================================

  function showLoader(msg) {
    if (loaderStatus) loaderStatus.textContent = msg || "Running AI Decision Battle...";
    if (battleLoader) {
      battleLoader.classList.add("active");
      battleLoader.removeAttribute("hidden");
      battleLoader.style.setProperty("display", "flex", "important");
    }
    if (window._battleLoaderTimer) clearTimeout(window._battleLoaderTimer);
    window._battleLoaderTimer = setTimeout(() => {
      hideLoader();
    }, 3000);
  }

  function hideLoader() {
    if (window._battleLoaderTimer) {
      clearTimeout(window._battleLoaderTimer);
      window._battleLoaderTimer = null;
    }
    if (battleLoader) {
      battleLoader.classList.remove("active");
      battleLoader.setAttribute("hidden", "true");
      battleLoader.style.setProperty("display", "none", "important");
    }
  }

  function escapeHtml(text) {
    if (!text) return "";
    return String(text)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#039;");
  }

  function formatMarkdownBold(text) {
    if (!text) return "";
    const escaped = escapeHtml(text);
    return escaped.replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>");
  }

  // ============================================================================
  // DOCUMENT ANALYSER FUNCTIONS
  // ============================================================================

  function openDocAnalyserModal() {
    if (!modalDocAnalyser) return;
    modalDocAnalyser.classList.add("active");
    modalDocAnalyser.removeAttribute("hidden");
    modalDocAnalyser.style.setProperty("display", "flex", "important");
    if (docCustomerMessage) docCustomerMessage.focus();
  }

  function closeDocAnalyserModal() {
    if (!modalDocAnalyser) return;
    modalDocAnalyser.classList.remove("active");
    modalDocAnalyser.setAttribute("hidden", "true");
    modalDocAnalyser.style.setProperty("display", "none", "important");
  }

  function handleDocFileSelect(file) {
    currentDocFilename = file.name;
    const sizeKb = (file.size / 1024).toFixed(1);

    if (filePreviewName) filePreviewName.textContent = file.name;
    if (filePreviewSize) filePreviewSize.textContent = `${sizeKb} KB`;
    if (filePreviewCard) filePreviewCard.style.display = "flex";
    if (dropzoneInner) dropzoneInner.style.display = "none";

    const reader = new FileReader();
    reader.onload = (e) => {
      currentDocBase64 = e.target.result;
    };
    reader.readAsDataURL(file);
  }

  async function runDocumentAnalysis() {
    const message = (docCustomerMessage ? docCustomerMessage.value : "").trim();
    if (!currentDocBase64 && !message) {
      alert("Please upload a document or enter your customer query to analyse!");
      return;
    }

    if (docResultsPanel) docResultsPanel.style.display = "none";
    if (docAnalysisLoading) docAnalysisLoading.style.display = "flex";
    if (docLoadingText) docLoadingText.textContent = "Scanning document, running OCR, and verifying claims...";
    if (docLoadingSub) docLoadingSub.textContent = "Checking image sharpness and scanning for prompt injections...";

    try {
      const payload = {
        message: message,
        filename: currentDocFilename || "document.txt",
        file_data: currentDocBase64,
        simulate_delay: 0,
      };

      const res = await fetch("/api/document/analyse", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });

      const data = await res.json();

      if (!res.ok && res.status !== 202) {
        throw new Error(data.error || "Analysis failed");
      }

      // Check if task was offloaded to background queue (>30s)
      if (res.status === 202 || data.status === "queued") {
        if (docLoadingText) docLoadingText.textContent = "Moved to background queue (>30s processing limit)...";
        if (docLoadingSub) docLoadingSub.textContent = `Task ID: ${data.task_id} · Polling background worker...`;
        await pollBackgroundDocTask(data.task_id);
      } else {
        renderDocAnalysisResults(data);
      }
    } catch (err) {
      alert("Analysis error: " + err.message);
    } finally {
      if (docAnalysisLoading) docAnalysisLoading.style.display = "none";
    }
  }

  async function pollBackgroundDocTask(taskId) {
    const maxPolls = 60;
    for (let i = 0; i < maxPolls; i++) {
      await new Promise((r) => setTimeout(r, 1000));
      try {
        const res = await fetch(`/api/document/status?task_id=${taskId}`);
        if (!res.ok) continue;
        const task = await res.json();

        if (task.status === "completed" && task.result) {
          renderDocAnalysisResults(task.result);
          return;
        } else if (task.status === "failed") {
          throw new Error(task.error || "Background task failed");
        }
      } catch (e) {
        // Continue polling
      }
    }
    throw new Error("Background processing timed out after 60 seconds.");
  }

  function renderDocAnalysisResults(data) {
    if (!docResultsPanel) return;
    docResultsPanel.style.display = "flex";

    const isVerified = data.status === "verified";
    const hasConflict = data.has_conflict;
    const isBlurred = data.status === "clarification_needed_blurred_image";
    const isSecurity = data.status === "rejected_security_violation" || data.status === "rejected_unsafe_file";

    let bannerClass = "clarification";
    let bannerTitle = "ℹ️ Clarification Needed";
    if (isVerified) {
      bannerClass = "verified";
      bannerTitle = "✅ Document & Claim Verified";
    } else if (hasConflict) {
      bannerClass = "conflict";
      bannerTitle = "⚠️ Discrepancy / Conflict Detected";
    } else if (isBlurred) {
      bannerClass = "blurred";
      bannerTitle = "📷 Low Quality / Blurred Image";
    } else if (isSecurity) {
      bannerClass = "security";
      bannerTitle = "🚫 Security Alert - File / Prompt Prohibited";
    }

    const ev = data.extracted_evidence || {};
    const conflicts = data.conflicts || [];
    const quality = data.image_quality || {};

    let conflictsHtml = "";
    if (conflicts.length > 0) {
      conflictsHtml = `
        <div class="conflict-table-box">
          <h4><span>⚠️</span> Detected Conflicts</h4>
          <table class="conflict-table">
            <thead>
              <tr>
                <th>Field</th>
                <th>Claimed in Message</th>
                <th>Found on Document</th>
                <th>Details</th>
              </tr>
            </thead>
            <tbody>
              ${conflicts
                .map(
                  (c) => `
                <tr>
                  <td><strong>${escapeHtml(c.field)}</strong></td>
                  <td style="color: #ef4444;">${escapeHtml(String(c.claimed || "N/A"))}</td>
                  <td style="color: #10b981;">${escapeHtml(String(c.evidence || "N/A"))}</td>
                  <td>${escapeHtml(c.detail || "")}</td>
                </tr>
              `
                )
                .join("")}
            </tbody>
          </table>
        </div>
      `;
    }

    docResultsPanel.innerHTML = `
      <div class="doc-status-banner ${bannerClass}">
        <span>${bannerTitle}</span>
        <span style="font-size: 11px; opacity: 0.8;">Processing time: ${data.processing_time_ms || 0} ms</span>
      </div>

      <div class="customer-response-callout">
        <strong>💬 Chatbot Response:</strong><br>
        ${escapeHtml(data.customer_response || "Analysis completed.")}
      </div>

      <div class="evidence-grid">
        <div class="evidence-tile">
          <span class="evidence-tile-label">Order ID</span>
          <span class="evidence-tile-val" style="color: #38bdf8;">${escapeHtml(ev.order_id || "None Detected")}</span>
        </div>
        <div class="evidence-tile">
          <span class="evidence-tile-label">Verified Amount</span>
          <span class="evidence-tile-val" style="color: #34d399;">${escapeHtml(ev.raw_amount_string || (ev.amount != null ? ev.amount : "None Detected"))}</span>
        </div>
        <div class="evidence-tile">
          <span class="evidence-tile-label">Document Date</span>
          <span class="evidence-tile-val">${escapeHtml(ev.date || "None Detected")}</span>
        </div>
        <div class="evidence-tile">
          <span class="evidence-tile-label">Detected Products</span>
          <span class="evidence-tile-val">${escapeHtml((ev.products || []).join(", ") || "None Detected")}</span>
        </div>
        <div class="evidence-tile">
          <span class="evidence-tile-label">Error Codes</span>
          <span class="evidence-tile-val" style="color: #f87171;">${escapeHtml((ev.error_codes || []).join(", ") || "None Detected")}</span>
        </div>
        <div class="evidence-tile">
          <span class="evidence-tile-label">Strict Grounding</span>
          <span class="evidence-tile-val" style="color: #a78bfa;">${ev.is_grounded ? "✓ Strict (No Hallucination)" : "Unverified"}</span>
        </div>
      </div>

      ${conflictsHtml}

      <div class="evidence-tile" style="margin-top: 4px;">
        <span class="evidence-tile-label">Image Sharpness & Quality</span>
        <span class="evidence-tile-val" style="font-size: 12px; font-weight: normal; color: #cbd5e1;">
          Status: <strong>${quality.quality_ok ? "Acceptable Quality" : "Blur / Low Quality Detected"}</strong>
          (Variance Score: <strong>${quality.score != null ? quality.score : "N/A"}</strong>, Threshold: ${quality.threshold || 35})
        </span>
      </div>
    `;
  }

  // ============================================================================
  // SUPPORT TICKET WORKFLOW HUB
  // ============================================================================

  function openTicketHubModal() {
    if (!modalTicketHub) return;
    modalTicketHub.classList.add("active");
    modalTicketHub.removeAttribute("hidden");
    modalTicketHub.style.setProperty("display", "flex", "important");
    if (ticketTranscriptInput) ticketTranscriptInput.focus();
    loadAgentRoster();
  }

  function closeTicketHubModal() {
    if (!modalTicketHub) return;
    modalTicketHub.classList.remove("active");
    modalTicketHub.setAttribute("hidden", "true");
    modalTicketHub.style.setProperty("display", "none", "important");
  }

  const TICKET_PRESET_SCENARIOS = {
    billing_critical: {
      transcript:
        "Customer (Samantha Reed, samantha.reed@example.com, +1-555-0199):\nI noticed an unauthorized charge of $1,450 for Enterprise Cloud Server on order ORD-2024-8899 on my Visa ending in 4111. My corporate card was charged twice and your tier-1 representative hung up! I demand an immediate reversal and escalation to senior billing management right now!",
      waiting_time: 4.5,
      tier: "vip",
      channel: "phone",
      evidence: "card_statement.pdf, receipt_cloud.png",
    },
    hardware_failure: {
      transcript:
        "Customer (David Kim, dkim@techworks.io, +1-555-0244):\nOur Dell Precision Mobile Workstation purchased under order ORD-2024-7744 has a defective GPU. The display panel freezes constantly with error ERR-GPU-88 and kernel crash. We have production deployment deadlines today and need an urgent hardware replacement or technician dispatch.",
      waiting_time: 2.0,
      tier: "vip",
      channel: "live_chat",
      evidence: "crash_log.txt, display_glitch.png",
    },
    missing_info: {
      transcript:
        "Customer:\nHey, my order arrived completely shattered in transit and nothing turns on. Can someone please help me get this fixed? I am extremely frustrated.",
      waiting_time: 0.5,
      tier: "standard",
      channel: "live_chat",
      evidence: "broken_box.jpg",
    },
    multi_issue: {
      transcript:
        "Customer (Alex Morgan, alex.m@enterprise.com, +1-555-0377):\nFirst issue: our shipment for order ORD-2024-3311 containing 10 developer monitors is 4 days overdue and tracking shows lost in transit.\nSecond issue: we noticed our software license subscription invoice for order ORD-2024-3312 was double billed $2,800 on card 5500-0000-0000-1234. Please separate and route these to the respective departments immediately.",
      waiting_time: 3.0,
      tier: "standard",
      channel: "email",
      evidence: "invoice_duplicate.pdf, tracking_stuck.png",
    },
    after_hours: {
      transcript:
        "Customer (Elena Rostova, elena@globaltrade.org, +1-555-0988):\nSubmitting critical escalation on Saturday evening. Order ORD-2024-1100 payment gateway returned fatal error ERR-GATEWAY-502. We need this resolved before Monday morning opening bell.",
      waiting_time: 14.0,
      tier: "vip",
      channel: "live_chat",
      evidence: "gateway_timeout.png",
    },
  };

  function loadTicketPresetScenario(key) {
    const sc = TICKET_PRESET_SCENARIOS[key];
    if (!sc) return;
    if (ticketTranscriptInput) ticketTranscriptInput.value = sc.transcript;
    if (ticketWaitingTime) ticketWaitingTime.value = sc.waiting_time;
    if (ticketCustomerTier) ticketCustomerTier.value = sc.tier;
    if (ticketChannel) ticketChannel.value = sc.channel;
    if (ticketEvidenceFiles) ticketEvidenceFiles.value = sc.evidence;

    showToast(`Loaded "${key.replace(/_/g, " ").toUpperCase()}" scenario preset.`);
  }

  function resetTicketForm() {
    if (ticketTranscriptInput) ticketTranscriptInput.value = "";
    if (ticketWaitingTime) ticketWaitingTime.value = "1.5";
    if (ticketCustomerTier) ticketCustomerTier.value = "standard";
    if (ticketChannel) ticketChannel.value = "live_chat";
    if (ticketEvidenceFiles) ticketEvidenceFiles.value = "";
    if (ticketResultsDisplay) ticketResultsDisplay.style.display = "none";
    if (ticketResultsEmpty) ticketResultsEmpty.style.display = "flex";
    document.querySelectorAll(".btn-preset-scenario").forEach((b) => b.classList.remove("active"));
  }

  async function loadAgentRoster() {
    if (!rosterViewContainer) return;
    try {
      const res = await fetch("/api/ticket/agents");
      if (!res.ok) return;
      const data = await res.json();
      const agentsList = data.agents || [];

      let rows = agentsList
        .map(
          (a) => `
        <tr>
          <td><strong>${escapeHtml(a.name)}</strong></td>
          <td><span style="color: ${a.status === "available" ? "#34d399" : a.status === "busy" ? "#fbbf24" : "#94a3b8"}">● ${escapeHtml(a.status)}</span></td>
          <td>${(a.skills || []).map((s) => `<span class="agent-tag">${escapeHtml(s)}</span>`).join(" ")}</td>
          <td><span style="font-family: monospace; font-weight: bold;">${a.current_workload != null ? a.current_workload : (a.active_workload || 0)} / ${a.max_workload || 5}</span> active</td>
        </tr>
      `
        )
        .join("");

      rosterViewContainer.innerHTML = `
        <table class="roster-table">
          <thead>
            <tr>
              <th>Agent</th>
              <th>Status</th>
              <th>Skills</th>
              <th>Workload</th>
            </tr>
          </thead>
          <tbody>
            ${rows}
          </tbody>
        </table>
      `;
    } catch (e) {
      console.error("Failed to load agent roster:", e);
    }
  }

  async function applyRuntimeSlaUpdate() {
    const p1 = parseFloat(slaP1Target ? slaP1Target.value : 2) || 2;
    const p2 = parseFloat(slaP2Target ? slaP2Target.value : 4) || 4;
    const p3 = parseFloat(slaP3Target ? slaP3Target.value : 8) || 8;
    const p4 = parseFloat(slaP4Target ? slaP4Target.value : 24) || 24;

    try {
      const res = await fetch("/api/ticket/sla/update", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          targets: {
            P1_CRITICAL: p1,
            P2_HIGH: p2,
            P3_MEDIUM: p3,
            P4_LOW: p4,
          },
        }),
      });

      const data = await res.json();
      if (!res.ok) throw new Error(data.error || "Failed to update SLA");

      showToast(`⚡ SLA policy updated at runtime! Recalculated ${data.recalculated_count || 0} active tickets.`);
    } catch (err) {
      alert("Error updating SLA: " + err.message);
    }
  }

  async function convertConversationToTicket() {
    const text = (ticketTranscriptInput ? ticketTranscriptInput.value : "").trim();
    if (!text) {
      alert("Please enter a customer conversation transcript or select a test scenario!");
      return;
    }

    const waitHours = parseFloat(ticketWaitingTime ? ticketWaitingTime.value : 0) || 0;
    const isVip = (ticketCustomerTier ? ticketCustomerTier.value : "standard") === "vip";
    const channel = ticketChannel ? ticketChannel.value : "live_chat";
    const evidenceRaw = ticketEvidenceFiles ? ticketEvidenceFiles.value : "";
    const evidence = evidenceRaw
      ? evidenceRaw
          .split(",")
          .map((s) => s.trim())
          .filter(Boolean)
      : [];

    if (ticketResultsEmpty) ticketResultsEmpty.style.display = "none";
    if (ticketResultsDisplay) ticketResultsDisplay.style.display = "none";
    if (ticketLoading) ticketLoading.style.display = "flex";

    try {
      const payload = {
        transcript: text,
        waiting_time_hours: waitHours,
        is_vip: isVip,
        channel: channel,
        evidence: evidence,
      };

      const res = await fetch("/api/ticket/create", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });

      const data = await res.json();
      if (!res.ok) throw new Error(data.error || "Failed to convert ticket");

      renderTicketResults(data);
      loadAgentRoster(); // Refresh workload counters
    } catch (err) {
      alert("Workflow Error: " + err.message);
      if (ticketResultsEmpty) ticketResultsEmpty.style.display = "flex";
    } finally {
      if (ticketLoading) ticketLoading.style.display = "none";
    }
  }

  function renderTicketResults(data) {
    if (!ticketResultsDisplay) return;
    ticketResultsDisplay.style.display = "flex";
    ticketResultsDisplay.innerHTML = "";

    const isSplit = data.split_count && data.split_count > 1;
    const tickets = isSplit ? data.tickets || [] : [data.ticket || data];

    if (isSplit) {
      const banner = document.createElement("div");
      banner.className = "ticket-link-banner split";
      banner.innerHTML = `
        <span>🔀</span>
        <span>Compound multi-issue conversation detected! Automatically separated into <strong>${tickets.length} distinct linked tickets</strong>.</span>
      `;
      ticketResultsDisplay.appendChild(banner);
    }

    tickets.forEach((t) => {
      ticketResultsDisplay.appendChild(buildTicketCardElement(t));
    });
  }

  function buildTicketCardElement(t) {
    const card = document.createElement("div");
    const pClass = (t.priority || "P3_MEDIUM").toLowerCase().replace(/_/g, "-");
    card.className = `ticket-card priority-${pClass}`;

    const dim = t.priority_breakdown || {};
    const getDimScore = (val) => {
      if (val == null) return 0;
      if (typeof val === "object" && val.score != null) return val.score;
      return typeof val === "number" ? val : parseFloat(val) || 0;
    };

    const sevScore = getDimScore(dim.severity);
    const sentScore = getDimScore(dim.sentiment);
    const waitScore = getDimScore(dim.waiting_time);
    const impScore = getDimScore(dim.customer_impact);
    const slaScore = getDimScore(dim.sla_rules);

    const agentName = t.assigned_agent_name || (t.assigned_agent && t.assigned_agent.name) || (t.assigned_team ? `Unassigned (${t.assigned_team})` : "Queue Dispatcher");
    const agentId = t.assigned_agent_id || (t.assigned_agent && t.assigned_agent.agent_id);
    const agentTeam = t.assigned_team || (t.issue_category ? `${t.issue_category.toUpperCase()} Support` : "General Support");

    const targetSec = t.sla_target_seconds || (t.sla_info && t.sla_info.target_business_seconds) || 28800;
    const targetHours = (targetSec / 3600.0).toFixed(1);
    const deadline = t.sla_deadline || (t.sla_info && t.sla_info.target_deadline) || "Next Business Day";
    const consumedRatio = t.sla_consumed_ratio != null ? t.sla_consumed_ratio : ((t.sla_info && t.sla_info.elapsed_business_seconds ? t.sla_info.elapsed_business_seconds / targetSec : 0));
    const ratio = Math.min(Math.round(consumedRatio * 100), 100);

    const isBreached = Boolean(t.sla_breached || t.escalated || (t.sla_info && t.sla_info.state === "BREACHED"));
    const isWarning = Boolean(t.sla_warning || (t.sla_info && t.sla_info.state === "WARNING") || (!isBreached && ratio >= 75));
    let slaState = isBreached ? "BREACHED" : isWarning ? "WARNING" : "ON_TRACK";
    let slaBarClass = isBreached ? "breached" : isWarning ? "warning" : "on-track";

    const missing = t.missing_mandatory_fields || [];
    const clarificationText = t.clarification_prompt || t.clarification_message;
    const hasClarification = t.status === "PENDING_CUSTOMER_INFO" || missing.length > 0;

    let duplicateHtml = "";
    const dupParent = t.duplicate_of_ticket_id || t.duplicate_of;
    if (t.is_duplicate && dupParent) {
      duplicateHtml = `
        <div class="ticket-link-banner duplicate">
          <span>🔁</span>
          <span>Duplicate request detected! Merged/linked with original ticket <strong>${escapeHtml(dupParent)}</strong>.</span>
        </div>
      `;
    }

    const relList = t.related_ticket_ids || t.related_tickets || [];
    let relatedHtml = "";
    if (relList.length > 0) {
      relatedHtml = `
        <div class="ticket-link-banner related">
          <span>🔗</span>
          <span>Linked to related customer/order tickets: <strong>${relList.map(escapeHtml).join(", ")}</strong></span>
        </div>
      `;
    }

    let clarificationHtml = "";
    if (hasClarification) {
      clarificationHtml = `
        <div class="ticket-clarification-callout">
          <strong>⚠️ Missing Mandatory Information Detected</strong>
          <p>${escapeHtml(clarificationText || "Customer contact details or verified product/order identifier are required to proceed.")}</p>
          <div style="font-size: 11px; margin-top: 4px; color: #fde68a;">
            Missing fields: <strong>${missing.map(escapeHtml).join(", ")}</strong>
          </div>
        </div>
      `;
    }

    const customerName = t.customer_name || "Unidentified";
    const contact = [t.customer_email || t.contact_email, t.customer_phone || t.contact_phone].filter(Boolean).join(" · ") || "Missing Contact";
    const orderId = t.order_id || "None";
    const product = t.product || "General";

    let evidenceStr = "None";
    if (t.evidence && t.evidence.length > 0) {
      const parts = [];
      for (const item of t.evidence) {
        if (typeof item === "object") {
          for (const [k, v] of Object.entries(item)) {
            if (v) parts.push(`${k}: ${v}`);
          }
        } else if (item) {
          parts.push(String(item));
        }
      }
      if (parts.length > 0) evidenceStr = parts.join("; ");
    }

    const sentLabel = t.sentiment_label || "neutral";
    const sentConfPct = t.sentiment_confidence != null ? Math.round(t.sentiment_confidence * 100) : 0;
    const escalationHtml = t.escalated
      ? `
        <div class="escalation-alert-box">
          <strong>🚨 ESCALATION ACTIVATED</strong> · Condition: <strong>${escapeHtml(t.activated_condition || "ESCALATED")}</strong><br>
          <span>Reason: ${escapeHtml(t.escalation_reason || "Automatic escalation policy triggered.")}</span>
          ${t.conversation_summary ? `<div style="margin-top:4px; font-size:11px; opacity:0.9;">Summary: ${escapeHtml(t.conversation_summary)}</div>` : ""}
        </div>
      `
      : "";

    card.innerHTML = `
      <div class="ticket-header-row">
        <div class="ticket-badges-group">
          <span class="ticket-id-tag">${escapeHtml(t.ticket_id || "TCK-NEW")}</span>
          <span class="priority-pill ${escapeHtml(t.priority || "P3_MEDIUM")}">
            ${escapeHtml(t.priority || "P3_MEDIUM")}
          </span>
          <span class="status-pill ${escapeHtml(t.status || "OPEN")}">
            ${escapeHtml(t.status || "OPEN")}
          </span>
          <span class="sentiment-badge-pill ${escapeHtml(sentLabel)}">
            ${escapeHtml(sentLabel.toUpperCase())} (${sentConfPct}%)
          </span>
          ${t.is_vip ? '<span class="badge-mini" style="background: rgba(234, 179, 8, 0.2); border-color: #eab308; color: #fef08a;">⭐ VIP Customer</span>' : ""}
        </div>
        <div style="font-size: 11px; color: #94a3b8; font-family: monospace;">
          Category: ${escapeHtml((t.issue_category || "general").toUpperCase())}
        </div>
      </div>

      ${escalationHtml}
      ${duplicateHtml}
      ${relatedHtml}
      ${clarificationHtml}

      <!-- Extracted Entities -->
      <div class="ticket-entities-grid">
        <div class="entity-tile">
          <span class="entity-label">Customer</span>
          <span class="entity-val">${escapeHtml(customerName)}</span>
        </div>
        <div class="entity-tile">
          <span class="entity-label">Contact Details</span>
          <span class="entity-val ${contact === "Missing Contact" ? "missing" : ""}">${escapeHtml(contact)}</span>
        </div>
        <div class="entity-tile">
          <span class="entity-label">Order ID</span>
          <span class="entity-val" style="color: #38bdf8;">${escapeHtml(orderId)}</span>
        </div>
        <div class="entity-tile">
          <span class="entity-label">Product</span>
          <span class="entity-val">${escapeHtml(product)}</span>
        </div>
        <div class="entity-tile">
          <span class="entity-label">Issue Category</span>
          <span class="entity-val" style="color: #c084fc;">${escapeHtml(t.issue_category || "general")}</span>
        </div>
        <div class="entity-tile">
          <span class="entity-label">Evidence Attached</span>
          <span class="entity-val" style="font-size: 11px;">${escapeHtml(evidenceStr)}</span>
        </div>
      </div>

      <!-- 5-Dimensional Priority Scorecard -->
      <div class="priority-breakdown-card">
        <div class="priority-breakdown-header">
          <strong>📊 5-Dimensional Priority Scorecard</strong>
          <span class="priority-score-badge">Total Score: ${t.priority_score || 0} / 100</span>
        </div>
        <div class="priority-bars-grid">
          <div class="priority-dimension">
            <span class="dimension-label"><span>Severity</span> <span>${sevScore}/35</span></span>
            <div class="dimension-track"><div class="dimension-fill dim-sev" style="width: ${Math.round((sevScore / 35) * 100)}%;"></div></div>
          </div>
          <div class="priority-dimension">
            <span class="dimension-label"><span>Sentiment</span> <span>${sentScore}/20</span></span>
            <div class="dimension-track"><div class="dimension-fill dim-sent" style="width: ${Math.round((sentScore / 20) * 100)}%;"></div></div>
          </div>
          <div class="priority-dimension">
            <span class="dimension-label"><span>Waiting Time</span> <span>${waitScore}/15</span></span>
            <div class="dimension-track"><div class="dimension-fill dim-wait" style="width: ${Math.round((waitScore / 15) * 100)}%;"></div></div>
          </div>
          <div class="priority-dimension">
            <span class="dimension-label"><span>Customer Impact</span> <span>${impScore}/15</span></span>
            <div class="dimension-track"><div class="dimension-fill dim-imp" style="width: ${Math.round((impScore / 15) * 100)}%;"></div></div>
          </div>
          <div class="priority-dimension">
            <span class="dimension-label"><span>SLA Rules</span> <span>${slaScore}/15</span></span>
            <div class="dimension-track"><div class="dimension-fill dim-sla" style="width: ${Math.round((slaScore / 15) * 100)}%;"></div></div>
          </div>
        </div>
      </div>

      <!-- Intelligent Routing Card -->
      <div class="routing-info-card">
        <div class="agent-profile-snippet">
          <span class="agent-avatar">${agentId ? "🧑‍💻" : "⏳"}</span>
          <div class="agent-meta">
            <span class="agent-name">${escapeHtml(agentName)}</span>
            <div class="agent-skill-tags">
              <span class="agent-tag" style="background: rgba(99, 102, 241, 0.25); color: #c7d2fe;">${escapeHtml(agentTeam)}</span>
            </div>
          </div>
        </div>
        <div class="routing-reason-pill">
          ${escapeHtml(t.routing_reason || "Skill matching and capacity load balancing applied.")}
        </div>
      </div>

      <!-- SLA Business Calendar Clock & Gauge -->
      <div class="sla-clock-card">
        <div class="sla-clock-header">
          <strong><span>⏱️</span> SLA Business-Hours Countdown</strong>
          <span class="sla-state-badge ${slaState}">
            ${slaState === "BREACHED" ? "🚨 BREACHED (Auto Escalated)" : slaState === "WARNING" ? "⚠️ 75% WARNING ALERT" : "🟢 ON TRACK"}
          </span>
        </div>
        <div class="sla-progress-track">
          <div class="sla-progress-bar ${slaBarClass}" style="width: ${ratio}%;"></div>
          <div class="sla-marker-75" title="75% SLA Warning Threshold"></div>
        </div>
        <div class="sla-deadline-text">
          <span>Target: <strong>${targetHours} business hours</strong></span>
          <span>Target Deadline: <strong style="color: #f1f5f9;">${escapeHtml(deadline)}</strong></span>
        </div>
        <div style="font-size: 10px; color: #64748b;">
          🛡️ Calendar Exclusions: Weekends (Sat-Sun) and configured holidays are strictly excluded from SLA countdown.
        </div>
      </div>

      <!-- Masked Handoff Brief -->
      <div class="handoff-summary-card">
        <div class="handoff-header">
          <strong><span>🔒</span> Structured Masked Handoff Summary</strong>
          <button type="button" class="btn-copy-brief">
            📋 Copy Handoff Brief
          </button>
        </div>
        <div class="handoff-box">${escapeHtml(t.handoff_summary || "No handoff generated.")}</div>
      </div>
    `;

    // Wire copy button
    const copyBtn = card.querySelector(".btn-copy-brief");
    if (copyBtn) {
      copyBtn.addEventListener("click", () => {
        navigator.clipboard.writeText(t.handoff_summary || "");
        showToast("Masked handoff summary copied to clipboard! 📋");
      });
    }

    return card;
  }

  // ============================================================================
  // MULTILINGUAL SUPPORT CHAT & SESSION LAB CONTROLLER
  // ============================================================================

  function openMultilingualChatModal() {
    if (!modalMultilingualChat) return;
    modalMultilingualChat.classList.add("active");
    modalMultilingualChat.removeAttribute("hidden");
    modalMultilingualChat.style.display = "flex";
    updateSimClockDisplay();
    refreshChatSessionInspector();
  }

  function closeMultilingualChatModal() {
    if (!modalMultilingualChat) return;
    modalMultilingualChat.classList.remove("active");
    modalMultilingualChat.setAttribute("hidden", "");
    modalMultilingualChat.style.display = "none";
  }

  function getSimulatedIsoTime() {
    const dt = new Date(Date.now() + simulatedOffsetMinutes * 60000);
    return dt.toISOString();
  }

  function updateSimClockDisplay() {
    if (!simClockDisplay) return;
    simClockDisplay.textContent = simulatedOffsetMinutes === 0
      ? "Live (+0m)"
      : `Simulated (+${simulatedOffsetMinutes}m)`;
  }

  function renderChatFeedForCustomer(customerId) {
    if (!chatMessagesBox) return;
    const entries = chatFeedsByCustomer[customerId] || [];
    if (entries.length === 0) {
      chatMessagesBox.innerHTML = '<div class="chat-empty-hint">Send a message below or click a quick scenario above to test multilingual NLP, entity preservation, sentiment & session lifecycle.</div>';
      return;
    }
    chatMessagesBox.innerHTML = entries.map((item) => {
      if (item.role === "user") {
        return `<div class="chat-bubble user">${escapeHtml(item.text)}</div>`;
      }
      const d = item.meta || {};
      const sent = d.sentiment || {};
      const esc = d.escalation || {};
      return `
        <div class="chat-bubble bot">
          <div>${escapeHtml(item.text)}</div>
          <div class="chat-bubble-meta">
            <span>Reply: <strong>${escapeHtml((d.response_language || d.language || "en").toUpperCase())}</strong></span>
            <span>· Input detected: <strong>${escapeHtml((d.detected_language || d.language || "en").toUpperCase())}</strong> (${Math.round((d.language_confidence || 0) * 100)}%)${d.is_mixed_language ? " [MIXED]" : ""}</span>
            <span>· Intent: <strong>${escapeHtml(d.intent || "unknown")}</strong> (${Math.round((d.intent_confidence || 0) * 100)}%)</span>
            <span>· Sentiment: <strong>${escapeHtml((sent.label || "neutral").toUpperCase())}</strong> (${Math.round((sent.confidence || 0) * 100)}%)</span>
            ${d.needs_clarification ? `<span style="color:#fde68a;">· ⚠️ Clarification (${escapeHtml(d.clarification_reason || "")})</span>` : ""}
            ${esc.needed ? `<span style="color:#fca5a5;">· 🚨 Escalated (${escapeHtml(esc.activated_condition || "")})</span>` : ""}
          </div>
        </div>
      `;
    }).join("");
    chatMessagesBox.scrollTop = chatMessagesBox.scrollHeight;
  }

  async function sendMultilingualChatMessage() {
    if (!chatMessageInput) return;
    const msg = chatMessageInput.value.trim();
    if (!msg) return;
    const custId = chatCustomerSelect ? chatCustomerSelect.value : "customer_alice";
    chatMessageInput.value = "";

    chatFeedsByCustomer[custId] = chatFeedsByCustomer[custId] || [];
    chatFeedsByCustomer[custId].push({ role: "user", text: msg });
    renderChatFeedForCustomer(custId);

    try {
      const res = await fetch("/api/chat/message", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          customer_id: custId,
          message: msg,
          response_language: selectedChatLanguage === "auto" ? "" : selectedChatLanguage,
          simulated_time: getSimulatedIsoTime(),
        }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || "Chat request failed");

      chatFeedsByCustomer[custId].push({ role: "bot", text: data.reply, meta: data });
      renderChatFeedForCustomer(custId);
      updateChatInspectorFromResult(data);
    } catch (err) {
      showToast("Chat error: " + err.message, "error");
    }
  }

  function updateChatInspectorFromResult(data) {
    if (inspSessionMeta) {
      inspSessionMeta.textContent =
        `Session ID: ${data.session_id}\n` +
        `Status: ${data.session_status}\n` +
        `Reply language: ${(data.response_language || data.language || "en").toUpperCase()}\n` +
        `Detected input: ${(data.detected_language || data.language || "en").toUpperCase()} (Conf: ${Math.round((data.language_confidence || 0) * 100)}%)\n` +
        `Detected Langs: ${(data.detected_languages || []).join(", ") || data.language}\n` +
        `Context Messages: ${data.context_message_count}\n` +
        (data.restored_from_summary ? `Restored Summary: ${data.restored_summary}` : "");
    }
    if (inspEntities) {
      const e = data.entities || {};
      inspEntities.textContent =
        `Name: ${e.customer_name || "None"}\n` +
        `Active Order: ${e.active_order_id || "None"} (All: ${(e.order_ids || []).join(", ") || "None"})\n` +
        `Active Product: ${e.active_product_code || "None"} (All: ${(e.product_codes || []).join(", ") || "None"})\n` +
        `Active Date: ${e.active_date || "None"}\n` +
        `Corrections: ${(e.correction_log || []).length}`;
    }
    if (inspSentiment) {
      const s = data.sentiment || {};
      const esc = data.escalation || {};
      inspSentiment.textContent =
        `Sentiment: ${(s.label || "neutral").toUpperCase()} (${Math.round((s.confidence || 0) * 100)}%)\n` +
        `Sarcastic: ${Boolean(s.is_sarcastic)} | Urgent: ${Boolean(s.is_urgent)} | High-Risk: ${Boolean(s.is_high_risk)}\n` +
        `Escalated: ${Boolean(esc.needed)}\n` +
        (esc.needed ? `Condition: ${esc.activated_condition}\nReason: ${esc.reason}\nSummary: ${esc.conversation_summary}` : "No escalation triggered.");
    }
  }

  async function refreshChatSessionInspector() {
    const custId = chatCustomerSelect ? chatCustomerSelect.value : "customer_alice";
    try {
      const sim = encodeURIComponent(getSimulatedIsoTime());
      const res = await fetch(`/api/chat/session?customer_id=${encodeURIComponent(custId)}&simulated_time=${sim}`);
      if (!res.ok) return;
      const st = await res.json();
      if (inspSessionMeta) {
        inspSessionMeta.textContent =
          `Session ID: ${st.session_id || "None"}\n` +
          `Status: ${st.status}\n` +
          (st.ended_reason ? `Ended Reason: ${st.ended_reason}\n` : "") +
          (st.within_summary_retention != null ? `Within 24h Retention: ${st.within_summary_retention}\n` : "") +
          (st.summary ? `Summary: ${st.summary}` : "No active/archived session yet.");
      }
      if (inspEntities && st.entities) {
        const e = st.entities;
        inspEntities.textContent =
          `Name: ${e.customer_name || "None"}\n` +
          `Active Order: ${e.active_order_id || "None"} (All: ${(e.order_ids || []).join(", ") || "None"})\n` +
          `Active Product: ${e.active_product_code || "None"}\n` +
          `Active Date: ${e.active_date || "None"}`;
      }
    } catch {
      // Ignore inspection errors
    }
  }

  // Start app
  document.addEventListener("DOMContentLoaded", init);
})();