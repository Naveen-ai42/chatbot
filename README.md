# 🥊 AI Decision Battle – Multi-Agent Decision-Support Platform

An AI-powered decision-support platform designed to help users make better decisions by comparing multiple available options. People often find it difficult to choose the best option because they must consider several factors, such as cost, performance, reliability, accuracy, and risk.

**AI Decision Battle** deploys multiple specialized AI agents to analyze the same problem from different perspectives, evaluate contenders using Multi-Criteria Decision Analysis (MCDA / AHP), stage cross-fire debate rebuttals, and deliver an impartial Grand Arbiter recommendation.

---

## 🌟 Key Features

1. **5 Specialized AI Combatants:**
   - 🦅 **PennyWise AI** (*The Budget Hawk*): Ruthlessly prioritizes value-for-money, TCO, and cost-efficiency.
   - ⚡ **TurboMax AI** (*The Performance Titan*): Fights for peak compute power, throughput, and zero bottlenecks.
   - 🛡️ **Aegis AI** (*The Reliability & Risk Sentinel*): Focuses on thermal design, build materials, failure rates, and longevity.
   - 🎯 **Harmony AI** (*The UX & Pragmatist*): Champions real-world ergonomics, battery endurance, and daily comfort.
   - ⚖️ **OmniJudge AI** (*The Grand Arbiter*): Impartial meta-synthesizer conducting weighted multi-criteria arbitration.

2. **4-Stage Battle Arena:**
   - **Round 1 (Agent Stand & Pitches):** Each agent presents their champion with passionate arguments and domain rankings.
   - **Round 2 (Cross-Fire Debate):** Agents launch direct counter-arguments against rival picks, exposing hidden traps and bottlenecks.
   - **Round 3 (Multi-Criteria Scoreboard & Live Tuner):** Dynamic interactive sliders for Cost, Speed, Reliability, UX, and Risk. Sliders re-calculate composite scores and podium positions in real time!
   - **Round 4 (Grand Arbiter Verdict):** Gold trophy winner, conditional runner-up rules, strategic trade-off ledger, and personalized buyer personas.

3. **Pre-configured Presets (Including Problem Statement Example):**
   - 💻 **Laptop Under ₹55,000 for Coding, Battery Life & Entertainment** (Acer Swift Go 14 OLED, Lenovo ThinkBook 15 Gen 5, ASUS Vivobook 16X, HP 15s Ryzen 5).
   - 📱 **Smartphone Under ₹30,000** (OnePlus Nord 4, Nothing Phone (2a) Plus, Motorola Edge 50 Fusion).
   - ☁️ **Cloud Database Architecture** (Supabase vs Firebase Firestore vs AWS Aurora Serverless v2).
   - 💼 **Career Decision Dilemma** (Series-A AI Startup vs Tier-1 Tech MNC).

4. **Custom Battle Creator & AI Generation:**
   - Enter ANY dilemma and budget constraint.
   - Click **"Auto-Generate with AI"** to generate realistic candidate options, specs, pros, cons, and ratings.
   - Launch custom battles with instant simulated arena synthesis.

5. **Multi-Modal Document & Invoice Analyser:**
   - **OCR & Entity Extraction:** Extracts Order IDs, Dates, Amounts/Currencies, Products, and Error Codes strictly grounded in the document evidence.
   - **Cross-Verification with Customer Messages:** Identifies discrepancies and mismatches between customer claims and document evidence.
   - **Blur & Quality Detection:** Edge-variance convolution detects blurry/low-resolution images and requests clearer photographs or digital PDFs.
   - **Strict Grounding:** Never hallucinates or invents missing values; flags missing fields explicitly.
   - **PII & Payment Data Masking:** Automatically masks credit cards, CVVs, SSNs, phone numbers, and emails in logs and summaries.
   - **Safety & Injection Defense:** Blocks dangerous executable extensions and magic bytes (`MZ`, `ELF`, shebang) and rejects adversarial prompt-injections embedded in documents or user messages.
   - **Background Async Queue (>30s):** Requests exceeding 30 seconds are automatically queued with task tickets and polling endpoints.
   - **Configurable Retention Policy:** Uploaded documents are automatically purged after the configured retention period.

6. **Unresolved Conversation to Support Ticket Workflow & SLA Hub:**
   - **Entity Extraction & Mandatory Validation:** Extracts customer identity, email, phone, order ID, product, issue domain, and evidence. Detects missing mandatory contact or order information and generates targeted clarification prompts (`PENDING_CUSTOMER_INFO`).
   - **5-Dimensional Priority Scoring:** Evaluates Severity (0-35), Sentiment (0-20), Waiting Time (0-15), Customer Impact (0-15), and SLA Rules (0-15) mapping to `P1_CRITICAL`, `P2_HIGH`, `P3_MEDIUM`, and `P4_LOW`.
   - **Intelligent Routing:** Assigns tickets based on agent skills (`billing`, `hardware`, `technical`, `shipping`, `vip_support`), live availability (`available`, `busy`, `offline`), and least-connections workload balancing. Safely queues after-hours requests (`AFTER_HOURS_HOLD`) and flags unavailable teams (`TEAM_UNAVAILABLE`).
   - **Business Calendar SLA Engine:** Calculates deadlines strictly excluding weekends (Saturday/Sunday) and configured company holidays. Issues proactive warnings when 75% of target business time is consumed, and automatically escalates priority and status upon breach.
   - **Deduplication & Issue Splitting:** Detects duplicate requests, links related customer/order tickets, and automatically separates compound multi-issue conversations into distinct cross-linked support tickets.
   - **Structured Masked Handoff Brief:** Produces an operational handoff brief with all sensitive names, credit cards, CVVs, phones, and emails strictly masked.
   - **Runtime SLA Configuration:** Dynamically adjusts SLA target durations and re-evaluates active deadlines without system restarts.

7. **Instant Demo Access & Zero Extra Dependencies:**
   - Runs out-of-the-box using Python (`http.server`, Pillow, pypdf, pytesseract).
   - 1-click **"⚡ Instant Demo Access (Guest Pass)"** on the login screen.
   - Full Markdown brief export, clipboard copy, and print-to-PDF ready.

8. **Indian-Language Support Chat:**
   - The chat language control supports auto-detection and all 22 languages in India's Eighth Schedule.
   - The selected language is sent to the backend for intent-based replies; the local templates preserve order, product, and date identifiers.
   - Responses acknowledge requests rather than claiming that a cancellation, refund, or other real-world action has been completed.

9. **Website Language:**
   - Use the **Website language** selector in the top navigation (or on the login page) to switch the interface between English and 10 Indian languages: Hindi, Bengali, Telugu, Marathi, Tamil, Urdu, Gujarati, Kannada, Odia, and Malayalam.
   - The choice is saved in the browser and shared by the login page and decision arena; core navigation, login, and arena labels also apply to dynamically rendered elements.
   - Product names, user-entered content, and generated decision analysis may remain in English. Core navigation, arena stage descriptions, and login labels are translated; the chat's separate reply-language selector continues to support all 22 scheduled Indian languages.

---

## 🚀 Quick Start

### 1. Run Server

```powershell
.\.venv\Scripts\python.exe main.py
# Or if python is in your PATH:
python main.py
```

Open your browser to: **[http://127.0.0.1:8000](http://127.0.0.1:8000)**

Click **"⚡ Instant Demo Access (Guest Pass)"** to enter the arena immediately:
- Click **"🎫 Support Tickets"** in the top navigation to test the ticket workflow engine, test presets, 5D priority scores, SLA calendars, and masked handoffs.
- Click **"🔍 Document Analyser"** in the top navigation bar to test multi-modal document and invoice verification.
- Click **"💬 Support Chat"**, choose a reply language, select **"Change language"**, then send an order, refund, or delivery question to see the localized intent-based response.
- Use **Website language** in the top navigation to switch the website interface between English and the 10 listed Indian languages.

### 2. Optional LLM Integration

If you want live dynamic LLM generation for custom prompts, set your API key before starting:

```powershell
$env:OPENAI_API_KEY = "your-api-key"
.\.venv\Scripts\python.exe main.py
```

---

## 🧪 Run Unit Tests

Execute the comprehensive test suite:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

All 82 unit and integration tests cover:
- **Support Ticket Conversion & SLA Routing:**
  - Entity extraction (customer identity, contact details, order ID, product, evidence)
  - Mandatory field validation and targeted clarification requests
  - 5-dimensional priority scoring (`P1` to `P4`)
  - Intelligent routing (agent skills, availability, workload balancing)
  - After-hours holding and unavailable team queuing
  - Business calendar exclusion (weekends and holidays)
  - 75% SLA consumption warning triggers
  - Automatic breach escalation and priority elevation
  - Deduplication and compound multi-issue separation
  - Masked handoff briefs (PII & card numbers redacted)
  - Runtime adjustments to SLA policies and deadline recalculation
  - API endpoints (`/api/ticket/create`, `/api/ticket/get`, `/api/ticket/list`, `/api/ticket/agents`, `/api/ticket/sla/update`)
- **Document & Invoice Analyser:**
  - Blurred image & low-resolution detection and clarification requests
  - Mismatched invoice & order ID / amount discrepancy detection
  - Strict grounding (never invent missing values)
  - PII and payment information masking (credit cards, CVVs, SSNs, phones, emails)
  - Safety scanning & adversarial prompt-injection defense
  - Background async queue management (>30s timeout offload)
  - Expired file purging & retention lifecycle
- **Multi-Agent Battle Arena:**
  - Multi-agent battle evaluation & multi-criteria weighted scoring
  - Presets, export markdown, and custom battle option generation
