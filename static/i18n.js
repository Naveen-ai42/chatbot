(function () {
  "use strict";

  const translations = {
    hi: {
      "AI DECISION BATTLE": "एआई निर्णय मुकाबला",
      "Multi-Agent Support Arena": "बहु-एजेंट सहायता मंच",
      "Featured Battles": "विशेष मुकाबले",
      "Support Chat": "सहायता चैट",
      "Document Analyser": "दस्तावेज़ विश्लेषक",
      "Support Tickets": "सहायता टिकट",
      "Guide": "मार्गदर्शिका",
      "New Battle": "नया मुकाबला",
      "Export": "निर्यात",
      "Guest User": "अतिथि उपयोगकर्ता",
      "Sign out / Switch user": "साइन आउट / उपयोगकर्ता बदलें",
      "Website language": "वेबसाइट की भाषा",
      "English": "अंग्रेज़ी",
      "Hindi": "हिन्दी",
      "Tech & Gadgets": "तकनीक और गैजेट",
      "Budget: ₹55,000": "बजट: ₹55,000",
      "5 AI Agents Active": "5 एआई एजेंट सक्रिय",
      "Contenders": "विकल्प",
      "AI Agents": "एआई एजेंट",
      "Battle Rounds": "मुकाबले के चरण",
      "THE AI COMBATANTS": "एआई प्रतियोगी",
      "Each agent evaluates candidates through their unique philosophy and specialized weighting.": "हर एजेंट अपने खास दृष्टिकोण और प्राथमिकताओं से विकल्पों का मूल्यांकन करता है।",
      "✨ Click any agent to view their pick": "✨ एजेंट का चुनाव देखने के लिए उस पर क्लिक करें",
      "Agent Stand & Pitches": "एजेंट की राय और प्रस्तुति",
      "Specialized Rankings": "विशेष रैंकिंग",
      "Cross-Fire Debate": "आमने-सामने बहस",
      "Heated Rebuttals & Clashes": "तर्क-वितर्क और जवाब",
      "Multi-Criteria Scoreboard": "बहु-मापदंड स्कोरबोर्ड",
      "Live Interactive Tuner": "लाइव प्राथमिकता समायोजन",
      "Grand Arbiter Verdict": "मुख्य निर्णायक का फैसला",
      "Synthesis & Winner": "निष्कर्ष और विजेता",
      "Round 1: Initial Stances & Champion Pitches": "चरण 1: शुरुआती राय और पसंदीदा विकल्प",
      "Every AI agent examines the options based on their specialized priorities and crowns their individual champion.": "हर एआई एजेंट अपनी प्राथमिकताओं के आधार पर विकल्पों की जाँच करता है और अपना पसंदीदा विकल्प चुनता है।",
      "Next: See agents challenge each other's champion choices in Round 2.": "अगला: चरण 2 में एजेंटों को एक-दूसरे के चुनावों पर चुनौती देते देखें।",
      "Proceed to Round 2: Cross-Fire Debate ➔": "चरण 2 की बहस पर जाएँ ➔",
      "Round 2: Cross-Fire Debate & Counter-Attacks": "चरण 2: आमने-सामने बहस और जवाबी तर्क",
      "Agents challenge rival picks, exposing hidden thermal bottlenecks, diminishing budget returns, and durability risks.": "एजेंट एक-दूसरे के चुनावों की जाँच करते हैं और प्रदर्शन, लागत तथा टिकाऊपन से जुड़े जोखिम सामने लाते हैं।",
      "⬅️ Back to Pitches": "⬅️ पिछली राय पर जाएँ",
      "Next: Fine-tune priority weights on the interactive scoreboard.": "अगला: स्कोरबोर्ड पर प्राथमिकताओं का महत्व तय करें।",
      "Proceed to Round 3: Live Scoreboard ➔": "चरण 3 के लाइव स्कोरबोर्ड पर जाएँ ➔",
      "Round 3: Multi-Criteria Decision Scoreboard": "चरण 3: बहु-मापदंड निर्णय स्कोरबोर्ड",
      "Drag the priority sliders or select a profile below. Scores and rankings re-calculate in real time!": "प्राथमिकता स्लाइडर बदलें या नीचे कोई प्रोफ़ाइल चुनें। स्कोर और रैंकिंग तुरंत अपडेट होंगे!",
      "📊 Podium Cards": "📊 रैंकिंग कार्ड",
      "📑 Detailed Matrix": "📑 विस्तृत तुलना",
      "🎛️ Customize Decision Priorities": "🎛️ निर्णय प्राथमिकताएँ बदलें",
      "Normalized Multi-Criteria Weighting": "संतुलित बहु-मापदंड महत्व",
      "Quick Profiles:": "त्वरित प्रोफ़ाइल:",
      "⚖️ Balanced": "⚖️ संतुलित",
      "💰 Budget Value": "💰 बजट और मूल्य",
      "⚡ Raw Power": "⚡ प्रदर्शन",
      "🛡️ Durability": "🛡️ टिकाऊपन",
      "🎯 Everyday UX": "🎯 रोज़मर्रा का उपयोग",
      "↺ Reset": "↺ रीसेट",
      "💰 Cost & Value": "💰 लागत और मूल्य",
      "Price savings, maintenance & value/rupee": "बचत, रखरखाव और पैसे का मूल्य",
      "⚡ Performance": "⚡ प्रदर्शन",
      "Processor speed, compilation & benchmarks": "प्रोसेसर गति और प्रदर्शन माप",
      "🛡️ Reliability": "🛡️ भरोसेमंद",
      "Build quality, thermals & drop endurance": "बनावट, गर्मी नियंत्रण और टिकाऊपन",
      "🎯 Practical UX": "🎯 उपयोग में सुविधा",
      "Battery runtime, display quality & weight": "बैटरी, स्क्रीन और वज़न",
      "⚠️ Risk Defense": "⚠️ जोखिम से सुरक्षा",
      "Future obsolescence & repair protection": "पुराना पड़ने और मरम्मत का जोखिम",
      "⬅️ Back to Debates": "⬅️ बहस पर वापस जाएँ",
      "Next: Review the Grand Arbiter's final verdict & persona recommendations.": "अगला: निर्णायक का अंतिम फैसला और सुझाव देखें।",
      "Reveal Round 4: Grand Arbiter Verdict 🏆": "चरण 4 का अंतिम फैसला देखें 🏆",
      "Round 4: Grand Arbiter Consensus & Verdict": "चरण 4: निर्णायक का निष्कर्ष और फैसला",
      "Impartial meta-synthesis integrating all agent arguments, multi-criteria scores, and trade-offs.": "सभी एजेंटों के तर्क, स्कोर और समझौतों को मिलाकर निष्पक्ष निष्कर्ष।",
      "Final Decision": "अंतिम निर्णय",
      "Ready to share or archive this decision? Export the full brief.": "इस निर्णय को साझा या सहेजना चाहते हैं? पूरी रिपोर्ट निर्यात करें।",
      "📥 Export Executive Decision Brief": "📥 निर्णय रिपोर्ट निर्यात करें",
      "✨ Launch New Decision Battle": "✨ नया निर्णय मुकाबला शुरू करें",
      "Define your dilemma or let AI automatically discover candidate options and criteria.": "अपना निर्णय प्रश्न लिखें या एआई से विकल्प और मापदंड सुझाने दें।",
      "What decision are you trying to make?": "आपको कौन-सा निर्णय लेना है?",
      "Budget or Primary Constraint": "बजट या मुख्य सीमा",
      "🪄 Auto-Generate Contenders": "🪄 विकल्प अपने-आप बनाएँ",
      "Contenders to Compare (Minimum 2)": "तुलना के विकल्प (कम-से-कम 2)",
      "+ Add Contender": "+ विकल्प जोड़ें",
      "Cancel": "रद्द करें",
      "🥊 Enter Battle Arena": "🥊 मुकाबला शुरू करें",
      "Enter Battle Arena": "मुकाबला शुरू करें",
      "Enter your decision above": "ऊपर अपना निर्णय लिखें",
      "e.g. Best laptop under ₹55,000 for coding, battery life and entertainment, OR Electric vs Hybrid car for 50km daily commute...": "उदाहरण: कोडिंग और बैटरी के लिए ₹55,000 तक का लैपटॉप, या 50 किमी दैनिक यात्रा के लिए इलेक्ट्रिक बनाम हाइब्रिड कार...",
      "e.g. ₹55,000 or $500/month or 2-year horizon": "उदाहरण: ₹55,000, ₹500 प्रति माह या 2 वर्ष की अवधि",
      "Click": "क्लिक करें",
      "to preview contenders, or click": "विकल्प देखने के लिए, या क्लिक करें",
      "to simulate immediately!": "तुरंत सिमुलेशन शुरू करने के लिए!",
      "or": "या",
      "Auto-Generate Options with AI": "एआई से विकल्प अपने-आप बनाएँ",
      "Close modal": "विंडो बंद करें",
      "e.g.": "उदाहरण",
      "\"Electric car vs Petrol car\"": "\"इलेक्ट्रिक कार बनाम पेट्रोल कार\"",
      "\"React vs Angular vs Vue\"": "\"React बनाम Angular बनाम Vue\"",
      "\"Python vs Go\"": "\"Python बनाम Go\"",
      "💡 How AI Decision Battle Works": "💡 एआई निर्णय मुकाबला कैसे काम करता है",
      "Got it! Return to Arena": "समझ गया! मुकाबले पर लौटें",
      "🔍 Multi-Modal Document & Invoice Analyser": "🔍 दस्तावेज़ और बिल विश्लेषक",
      "Click to upload or drag & drop document / image": "दस्तावेज़ / छवि चुनने या यहाँ छोड़ने के लिए क्लिक करें",
      "Customer Message / Claim": "ग्राहक का संदेश / दावा",
      "⚡ Analyse & Verify Document": "⚡ दस्तावेज़ जाँचें",
      "Close": "बंद करें",
      "🎫 Unresolved Conversation to Support Ticket Workflow": "🎫 सहायता टिकट बनाएँ",
      "Test Scenarios:": "जाँच के उदाहरण:",
      "Customer Conversation Transcript": "ग्राहक बातचीत का विवरण",
      "Waiting Time (Hours)": "प्रतीक्षा समय (घंटे)",
      "Attached Evidence File Names (optional, comma-separated)": "संलग्न प्रमाण फ़ाइलें (वैकल्पिक)",
      "⚡ Convert Conversation to Ticket": "⚡ बातचीत से टिकट बनाएँ",
      "🔄 Reset Form": "🔄 फ़ॉर्म रीसेट करें",
      "⚙️ SLA & Roster Settings": "⚙️ SLA और टीम सेटिंग",
      "⚙️ Runtime SLA Policy & Business Calendar Settings": "⚙️ SLA नीति और कार्य-दिवस सेटिंग",
      "Apply Runtime SLA": "SLA लागू करें",
      "No Ticket Generated Yet": "अभी कोई टिकट नहीं बना",
      "Select a preset scenario above or enter customer conversation text, then click \"Convert Conversation to Ticket\".": "ऊपर उदाहरण चुनें या बातचीत लिखें, फिर “बातचीत से टिकट बनाएँ” पर क्लिक करें।",
      "💬 Multilingual Customer Support Chat": "💬 बहुभाषी ग्राहक सहायता चैट",
      "Reply language:": "जवाब की भाषा:",
      "Change language": "भाषा बदलें",
      "Auto-detect": "अपने-आप पहचानें",
      "Customer Session:": "ग्राहक सत्र:",
      "Reset Session": "सत्र रीसेट करें",
      "Simulated Clock:": "सिमुलेशन समय:",
      "Reset Clock": "समय रीसेट करें",
      "Send": "भेजें",
      "Session & Language State": "सत्र और भाषा",
      "Preserved Entities": "सहेजी गई जानकारी",
      "Sentiment & Escalation": "भावना और प्राथमिकता",
      "No messages sent yet.": "अभी कोई संदेश नहीं भेजा गया।",
      "None yet.": "अभी कुछ नहीं।",
      "Waiting for analysis...": "विश्लेषण की प्रतीक्षा है...",
      "Website language:": "वेबसाइट की भाषा:",
      "English (Default)": "अंग्रेज़ी (डिफ़ॉल्ट)",
      "हिन्दी (Hindi)": "हिन्दी",
      "Reply:": "जवाब की भाषा:",
      "Input detected:": "पहचानी गई भाषा:",
      "Intent:": "अनुरोध:",
      "Sentiment:": "भावना:",
      "No clashes recorded.": "कोई बहस दर्ज नहीं है।",
      "CLASHES WITH": "के साथ बहस",
      "Critique of": "इसकी समीक्षा:",
      "Referee Synthesis:": "निर्णायक का निष्कर्ष:",
      "GRAND ARBITER TOP RECOMMENDATION": "मुख्य निर्णायक की शीर्ष सिफ़ारिश",
      "Best Alternative (Runner-Up)": "दूसरा सबसे अच्छा विकल्प",
      "RANK #": "रैंक #",
      "Champion:": "पसंदीदा:",
      "Pick:": "चुनाव:",
      "Agent's Top 3 Rankings": "एजेंट की शीर्ष 3 रैंकिंग",
      "Cost": "लागत",
      "Power": "शक्ति",
      "Build": "बनावट",
      "Safety": "सुरक्षा",
      "Error generating report:": "रिपोर्ट बनाने में त्रुटि:",
      "Generating decision report...": "निर्णय रिपोर्ट बनाई जा रही है...",
      "No report generated.": "कोई रिपोर्ट नहीं बनी।",
      "Copied!": "कॉपी हो गया!",
      "Running AI Decision Battle...": "एआई निर्णय मुकाबला चल रहा है...",
      "Scanning document, running OCR, and verifying claims...": "दस्तावेज़ स्कैन और दावों की जाँच हो रही है...",
      "Decision Analyst": "निर्णय विश्लेषक",
      "Laptop Under ₹55k": "₹55 हज़ार तक लैपटॉप",
      "Phone Under ₹30k": "₹30 हज़ार तक फ़ोन",
      "Cloud Database": "क्लाउड डेटाबेस",
      "Career Dilemma": "करियर का निर्णय",
      "Enter AI Decision Battle Arena · Authentication": "एआई निर्णय मुकाबला · लॉगिन",
      "AI DECISION BATTLE · Multi-Agent Decision Platform": "एआई निर्णय मुकाबला · बहु-एजेंट मंच",
      "AI DECISION BATTLE · Multi-Agent Arena": "एआई निर्णय मुकाबला · बहु-एजेंट मंच",
      "AI Agents Roster": "एआई एजेंट सूची",
      "Decision Battle": "निर्णय मुकाबला",
      "Stage 1 of 4": "चरण 1 / 4",
      "Stage 2 of 4": "चरण 2 / 4",
      "Stage 3 of 4": "चरण 3 / 4",
      "Stage 4 of 4": "चरण 4 / 4",
      "RANK #1": "रैंक #1",
      "RANK #2": "रैंक #2",
      "RANK #3": "रैंक #3",
      "🏆 Pick:": "🏆 चुनाव:",
      "Champion:": "पसंदीदा:",
      "Round 1": "चरण 1",
      "Round 2": "चरण 2",
      "Round 3": "चरण 3",
      "Round 4": "चरण 4",
      "Launch New Decision Battle": "नया निर्णय मुकाबला शुरू करें",
      "Auto-Generate Options with AI": "एआई से विकल्प बनाएँ",
      "🤖 Generating with AI...": "🤖 एआई विकल्प बना रहा है...",
      "Auto-Generate Contenders": "विकल्प अपने-आप बनाएँ",
      "Error generating report: ": "रिपोर्ट बनाने में त्रुटि: ",
      "Generating with AI...": "एआई तैयार कर रहा है...",
      "Analyse & Verify Document": "दस्तावेज़ जाँचें",
      "Document Analysis Results": "दस्तावेज़ विश्लेषण परिणाम",
      "Test Scenarios:": "जाँच के उदाहरण:",
      "💥 P1 Critical: Billing Dispute": "💥 P1 गंभीर: बिलिंग विवाद",
      "💻 P2 High: Hardware Breakdown": "💻 P2 उच्च: हार्डवेयर खराबी",
      "❓ Missing Mandatory Info": "❓ ज़रूरी जानकारी नहीं है",
      "🔀 Multi-Issue Conversation (Split)": "🔀 कई समस्याएँ (अलग करें)",
      "🌙 After-Hours / SLA Escalation": "🌙 कार्य-समय के बाद / SLA बढ़ोतरी",
      "Include customer statements, order IDs, contact info, error codes": "ग्राहक के कथन, ऑर्डर आईडी, संपर्क और त्रुटि कोड शामिल करें",
      "Attached Evidence File Names (optional, comma-separated)": "संलग्न प्रमाण फ़ाइलें (वैकल्पिक, अल्पविराम से अलग करें)",
      "⚙️ SLA & Roster Settings": "⚙️ SLA और टीम सेटिंग",
      "5D Priority Score": "5D प्राथमिकता स्कोर",
      "Agent Skill Routing": "एजेंट कौशल के अनुसार आवंटन",
      "Business Calendar SLA": "कार्य-दिवस SLA",
      "Multi-Issue Separation": "कई समस्याओं को अलग करना",
      "Masked Handoff Brief": "गोपनीय जानकारी छिपाकर सारांश",
      "Converting Unresolved Conversation...": "अनसुलझी बातचीत से टिकट बनाया जा रहा है...",
      "Workflow Engine Active · Business Hours: Mon-Fri 09:00-18:00 (Weekends & Holidays Excluded)": "वर्कफ़्लो चालू · कार्य समय: सोम-शुक्र 09:00-18:00 (सप्ताहांत और छुट्टियाँ छोड़कर)",
      "💬 Multilingual Customer Support Chat": "💬 बहुभाषी ग्राहक सहायता चैट",
      "Choose an output language from India’s 22 scheduled languages or let the chat detect it. Replies use local intent-based templates, preserve order details, and never claim an order action was completed.": "भारत की 22 अनुसूचित भाषाओं में से जवाब की भाषा चुनें या चैट को भाषा पहचानने दें। जवाब अनुरोध का आशय रखते हैं और ऑर्डर कार्रवाई पूरी होने का झूठा दावा नहीं करते।",
      "Reply language:": "जवाब की भाषा:",
      "Language:": "भाषा:",
      "Detected input:": "पहचानी गई भाषा:",
      "Input detected:": "पहचानी गई भाषा:",
      "Auto-detect is on": "भाषा अपने-आप पहचानी जाएगी",
      "No active/archived session yet.": "अभी कोई सक्रिय या संग्रहित सत्र नहीं है।",
      "Send a message below or click a quick scenario above to test multilingual NLP, entity preservation, sentiment & session lifecycle.": "नीचे संदेश भेजें या ऊपर उदाहरण चुनकर भाषा, जानकारी और भावना विश्लेषण जाँचें।",
      "Isolated Sessions · Context Window: 15 Turns · Timeout: 30m · Summary Restore: 24h": "अलग सत्र · संदर्भ: 15 संदेश · समय सीमा: 30 मिनट · सारांश वापसी: 24 घंटे",
      "EN Entities": "अंग्रेज़ी जानकारी",
      "ES Switch": "स्पेनिश बदलाव",
      "FR Switch": "फ़्रेंच बदलाव",
      "HI/Hinglish": "हिन्दी/हिंग्लिश",
      "Mixed EN+ES": "अंग्रेज़ी + स्पेनिश",
      "Typos + Multi": "वर्तनी और कई अनुरोध",
      "Correction": "सुधार",
      "Sarcasm + HighRisk": "व्यंग्य और उच्च जोखिम",
      "Calm High-Risk": "गंभीर सुरक्षा मामला",
      "Low Confidence": "कम विश्वास",
      "🌐 Website language": "🌐 वेबसाइट की भाषा",
      "Website language": "वेबसाइट की भाषा",
      "Decision Arena": "निर्णय मंच",
      "Access Portal": "लॉगिन पोर्टल",
      "Online": "ऑनलाइन",
      "AI DECISION BATTLE": "एआई निर्णय मुकाबला",
      "MULTI-AGENT DECISION ENGINE": "बहु-एजेंट निर्णय प्रणाली",
      "Stop Guessing.": "अनुमान लगाना छोड़ें।",
      "Let 5 AI Agents Battle It Out.": "5 एआई एजेंटों को तुलना करने दें।",
      "🥊 Cross-Fire Debates": "🥊 आमने-सामने बहस",
      "⚖️ Live AHP Sliders": "⚖️ लाइव AHP स्लाइडर",
      "🏆 Arbiter Synthesis": "🏆 निर्णायक का निष्कर्ष",
      "POWERED BY MULTI-CRITERIA DECISION ANALYSIS (MCDA)": "बहु-मापदंड निर्णय विश्लेषण (MCDA) द्वारा संचालित",
      "LOCAL PRIVATE ACCESS": "स्थानीय निजी प्रवेश",
      "AI DECISION BATTLE · MULTI-AGENT ARENA": "एआई निर्णय मुकाबला · बहु-एजेंट मंच",
      "AI Decision Battle Overview": "एआई निर्णय मुकाबला परिचय",
      "Access Control": "प्रवेश नियंत्रण",
      "CURRENT ACTIVE SESSION": "वर्तमान सक्रिय सत्र",
      "Enter Decision Arena": "निर्णय मंच में प्रवेश करें",
      "Sign Out / Switch User": "साइन आउट / उपयोगकर्ता बदलें",
      "ARENA GATEWAY": "मंच प्रवेश द्वार",
      "Launch directly as guest or sign in with your local account.": "अतिथि के रूप में प्रवेश करें या अपने खाते से साइन इन करें।",
      "Instant Demo Access (Guest Pass)": "तुरंत डेमो प्रवेश (अतिथि)",
      "No registration needed · 1-click launch": "पंजीकरण ज़रूरी नहीं · एक क्लिक में प्रवेश",
      "Quick fill:": "त्वरित भरें:",
      "Auto-fill Naveen account": "Naveen खाते की जानकारी भरें",
      "Quick Guest": "अतिथि प्रवेश",
      "OR ACCOUNT ACCESS": "या खाते से प्रवेश करें",
      "Sign In": "साइन इन",
      "Create Account": "खाता बनाएँ",
      "Reset Password": "पासवर्ड रीसेट करें",
      "Username": "उपयोगकर्ता नाम",
      "e.g. naveen": "जैसे naveen",
      "Password": "पासवर्ड",
      "Your password": "आपका पासवर्ड",
      "Show password": "पासवर्ड दिखाएँ",
      "Hide password": "पासवर्ड छिपाएँ",
      "Sign in to Battle Arena": "मुकाबला मंच में साइन इन करें",
      "Need help? Pre-configured account: username": "मदद चाहिए? पहले से बना खाता: उपयोगकर्ता नाम",
      "/ password": "/ पासवर्ड",
      "Session Protected": "सत्र सुरक्षित",
      "AI Decision Battle · Multi-Agent Decision Platform": "एआई निर्णय मुकाबला · बहु-एजेंट निर्णय मंच",
      "NEW OPERATOR": "नया उपयोगकर्ता",
      "Create Decision Account": "निर्णय खाता बनाएँ",
      "Register a local account to persist battle scenarios.": "मुकाबले सहेजने के लिए स्थानीय खाता बनाएँ।",
      "Choose Password": "पासवर्ड चुनें",
      "Min 5 characters": "कम-से-कम 5 अक्षर",
      "Create Account & Enter": "खाता बनाएँ और प्रवेश करें",
      "Create a secure password": "सुरक्षित पासवर्ड बनाएँ",
      "ACCOUNT RECOVERY": "खाता पुनर्प्राप्ति",
      "Reset Account Password": "खाते का पासवर्ड रीसेट करें",
      "Enter your username and your new password to update it.": "पासवर्ड बदलने के लिए उपयोगकर्ता नाम और नया पासवर्ड लिखें।",
      "New Password": "नया पासवर्ड",
      "Enter your new password": "नया पासवर्ड लिखें",
      "Update Password & Sign In": "पासवर्ड बदलें और साइन इन करें",
      "Authenticating...": "सत्यापन हो रहा है...",
      "Active Explorer": "सक्रिय उपयोगकर्ता",
      "Guest Explorer": "अतिथि उपयोगकर्ता",
      "⚡ Guest": "⚡ अतिथि",
      "Click to upload or drag & drop document / image": "दस्तावेज़ / छवि चुनने या यहाँ छोड़ने के लिए क्लिक करें",
      "Supports PDFs, screenshots, invoices, receipts, product images (.png, .jpg, .webp, .pdf, .txt)": "PDF, स्क्रीनशॉट, बिल, रसीद और उत्पाद छवियाँ समर्थित हैं",
      "Sensitive data masked in logs": "लॉग में संवेदनशील जानकारी छिपाई जाती है",
      "No clashes recorded.": "कोई बहस दर्ज नहीं है।",
      "Referee Synthesis:": "निर्णायक का निष्कर्ष:",
      "Weighted Score": "भारित स्कोर",
      "Tailored Recommendations: Who Should Pick What": "व्यक्तिगत सुझाव: किसे क्या चुनना चाहिए",
      "Best Laptop Under ₹55,000 for Coding, Battery Life & Entertainment": "कोडिंग, बैटरी और मनोरंजन के लिए ₹55,000 तक का सर्वश्रेष्ठ लैपटॉप",
      "A software engineering student / developer needs a reliable machine under ₹55,000 for multi-tab coding (VS Code, Docker, Node.js), long battery endurance on campus, and a vibrant display for entertainment and media streaming.": "सॉफ्टवेयर इंजीनियरिंग के विद्यार्थी या डेवलपर को ₹55,000 से कम में ऐसा भरोसेमंद लैपटॉप चाहिए जो कई टैब में कोडिंग (VS Code, Docker, Node.js), कैंपस में लंबी बैटरी और मनोरंजन के लिए शानदार डिस्प्ले संभाल सके।",
      "Comparing leading options for computer science students and developers balancing multi-tab compilation, campus battery endurance, and entertainment.": "कंप्यूटर विज्ञान के विद्यार्थियों और डेवलपर के लिए कई टैब में काम, कैंपस में लंबी बैटरी और मनोरंजन के बीच संतुलन बनाने वाले विकल्पों की तुलना।",
      "PennyWise, TurboMax, Aegis, Harmony & OmniJudge evaluate contenders from cost, speed, durability, ergonomics, and risk to deliver actionable consensus.": "PennyWise, TurboMax, Aegis, Harmony और OmniJudge लागत, गति, टिकाऊपन, सुविधा और जोखिम के आधार पर विकल्पों का मूल्यांकन करते हैं।",
      "Tech & Gadgets": "तकनीक और गैजेट",
      "Budget: ₹55,000": "बजट: ₹55,000",
      "Contenders": "विकल्प",
      "AI Agents": "एआई एजेंट",
      "Battle Rounds": "मुकाबले के चरण",
      "Each agent evaluates candidates through their unique philosophy and specialized weighting.": "हर एजेंट अपने खास दृष्टिकोण और प्राथमिकताओं से विकल्पों का मूल्यांकन करता है।",
      "✨ Click any agent to view their pick": "✨ एजेंट का चुनाव देखने के लिए उस पर क्लिक करें",
      "Every AI agent examines the options based on their specialized priorities and crowns their individual champion.": "हर एआई एजेंट अपनी प्राथमिकताओं के आधार पर विकल्पों की जाँच करता है और अपना पसंदीदा विकल्प चुनता है।",
      "Stage 1 of 4": "चरण 1 / 4",
      "Stage 2 of 4": "चरण 2 / 4",
      "Stage 3 of 4": "चरण 3 / 4",
      "Stage 4 of 4": "चरण 4 / 4",
      "Round 1: Initial Stances & Champion Pitches": "चरण 1: शुरुआती राय और पसंदीदा विकल्प",
      "Round 2: Cross-Fire Debate & Counter-Attacks": "चरण 2: आमने-सामने बहस और जवाबी तर्क",
      "Round 3: Multi-Criteria Decision Scoreboard": "चरण 3: बहु-मापदंड निर्णय स्कोरबोर्ड",
      "Round 4: Grand Arbiter Consensus & Verdict": "चरण 4: निर्णायक का निष्कर्ष और फैसला",
      "Drag the priority sliders or select a profile below. Scores and rankings re-calculate in real time!": "प्राथमिकता स्लाइडर बदलें या नीचे कोई प्रोफ़ाइल चुनें। स्कोर और रैंकिंग तुरंत अपडेट होंगे!",
      "Final Decision": "अंतिम निर्णय",
      "Ready to share or archive this decision? Export the full brief.": "इस निर्णय को साझा या सहेजना चाहते हैं? पूरी रिपोर्ट निर्यात करें।",
      "📥 Export Executive Decision Brief": "📥 निर्णय रिपोर्ट निर्यात करें",
      "What decision are you trying to make?": "आपको कौन-सा निर्णय लेना है?",
      "Budget or Primary Constraint": "बजट या मुख्य सीमा",
      "Customer Message / Claim": "ग्राहक का संदेश / दावा",
      "Waiting Time (Hours)": "प्रतीक्षा समय (घंटे)",
      "Customer Conversation Transcript": "ग्राहक बातचीत का विवरण",
      "Send": "भेजें",
      "Change language": "भाषा बदलें",
      "Auto-detect": "अपने-आप पहचानें",
    },
    bn: {
      "AI DECISION BATTLE": "এআই সিদ্ধান্তের লড়াই",
      "Multi-Agent Support Arena": "মাল্টি-এজেন্ট সহায়তা ক্ষেত্র",
      "Support Chat": "সহায়তা চ্যাট",
      "Document Analyser": "নথি বিশ্লেষক",
      "Support Tickets": "সহায়তা টিকিট",
      "Guide": "নির্দেশিকা",
      "New Battle": "নতুন লড়াই",
      "Export": "রপ্তানি",
      "Website language": "ওয়েবসাইটের ভাষা",
      "THE AI COMBATANTS": "এআই প্রতিযোগীরা",
      "Agent Stand & Pitches": "এজেন্টদের মতামত ও প্রস্তাব",
      "Specialized Rankings": "বিশেষ র‍্যাঙ্কিং",
      "Cross-Fire Debate": "পাল্টাপাল্টি বিতর্ক",
      "Multi-Criteria Scoreboard": "বহুমাপক স্কোরবোর্ড",
      "Grand Arbiter Verdict": "প্রধান বিচারকের রায়",
      "Synthesis & Winner": "সারসংক্ষেপ ও বিজয়ী",
      "Round 1": "পর্ব ১",
      "Round 2": "পর্ব ২",
      "Round 3": "পর্ব ৩",
      "Round 4": "পর্ব ৪",
      "Decision Arena": "সিদ্ধান্তের ক্ষেত্র",
      "Access Portal": "প্রবেশ পোর্টাল",
      "Online": "অনলাইন",
      "Stop Guessing.": "অনুমান করা বন্ধ করুন।",
      "Let 5 AI Agents Battle It Out.": "৫টি এআই এজেন্টকে তুলনা করতে দিন।",
      "MULTI-AGENT DECISION ENGINE": "মাল্টি-এজেন্ট সিদ্ধান্ত ইঞ্জিন",
      "🥊 Cross-Fire Debates": "🥊 পাল্টাপাল্টি বিতর্ক",
      "⚖️ Live AHP Sliders": "⚖️ লাইভ AHP স্লাইডার",
      "🏆 Arbiter Synthesis": "🏆 বিচারকের সারসংক্ষেপ",
      "POWERED BY MULTI-CRITERIA DECISION ANALYSIS (MCDA)": "বহুমাপক সিদ্ধান্ত বিশ্লেষণ (MCDA) দ্বারা পরিচালিত",
      "LOCAL PRIVATE ACCESS": "স্থানীয় ব্যক্তিগত প্রবেশ",
      "Sign In": "সাইন ইন",
      "Create Account": "অ্যাকাউন্ট তৈরি করুন",
      "Reset Password": "পাসওয়ার্ড পুনরায় সেট করুন",
      "Username": "ব্যবহারকারীর নাম",
      "e.g. naveen": "যেমন naveen",
      "Password": "পাসওয়ার্ড",
      "Your password": "আপনার পাসওয়ার্ড",
      "Show password": "পাসওয়ার্ড দেখান",
      "Sign in to Battle Arena": "সিদ্ধান্তের ক্ষেত্রে সাইন ইন করুন",
      "CURRENT ACTIVE SESSION": "বর্তমান সক্রিয় সেশন",
      "Enter Decision Arena": "সিদ্ধান্তের ক্ষেত্রে প্রবেশ করুন",
      "Sign Out / Switch User": "সাইন আউট / ব্যবহারকারী বদলান",
      "ARENA GATEWAY": "ক্ষেত্রের প্রবেশদ্বার",
      "Launch directly as guest or sign in with your local account.": "অতিথি হিসেবে প্রবেশ করুন অথবা স্থানীয় অ্যাকাউন্টে সাইন ইন করুন।",
      "Instant Demo Access (Guest Pass)": "তাৎক্ষণিক ডেমো প্রবেশ (অতিথি)",
      "No registration needed · 1-click launch": "নিবন্ধনের দরকার নেই · এক ক্লিকে প্রবেশ",
      "Quick fill:": "দ্রুত পূরণ:",
      "OR ACCOUNT ACCESS": "অথবা অ্যাকাউন্টে প্রবেশ করুন",
      "Need help? Pre-configured account: username": "সাহায্য দরকার? আগে থেকে তৈরি অ্যাকাউন্ট: ব্যবহারকারীর নাম",
      "Session Protected": "সেশন সুরক্ষিত",
      "Cancel": "বাতিল",
      "Close modal": "উইন্ডো বন্ধ করুন",
      "AI Decision Battle · Multi-Agent Decision Platform": "এআই সিদ্ধান্তের লড়াই · মাল্টি-এজেন্ট সিদ্ধান্ত প্ল্যাটফর্ম",
      "Enter AI Decision Battle Arena · Authentication": "এআই সিদ্ধান্তের ক্ষেত্রে প্রবেশ · লগইন"
      ,"Tech & Gadgets": "প্রযুক্তি ও গ্যাজেট"
      ,"Budget: ₹55,000": "বাজেট: ₹৫৫,০০০"
      ,"Contenders": "বিকল্পসমূহ"
      ,"AI Agents": "এআই এজেন্ট"
      ,"Battle Rounds": "প্রতিযোগিতার ধাপ"
      ,"Each agent evaluates candidates through their unique philosophy and specialized weighting.": "প্রতিটি এজেন্ট নিজস্ব দৃষ্টিভঙ্গি ও অগ্রাধিকারে বিকল্পগুলি মূল্যায়ন করে।"
      ,"✨ Click any agent to view their pick": "✨ পছন্দ দেখতে যেকোনো এজেন্টে ক্লিক করুন"
      ,"Every AI agent examines the options based on their specialized priorities and crowns their individual champion.": "প্রতিটি এআই এজেন্ট নিজস্ব অগ্রাধিকারে বিকল্পগুলি পরীক্ষা করে সেরা পছন্দ নির্ধারণ করে।"
      ,"Stage 1 of 4": "ধাপ ১ / ৪"
      ,"Stage 2 of 4": "ধাপ ২ / ৪"
      ,"Stage 3 of 4": "ধাপ ৩ / ৪"
      ,"Stage 4 of 4": "ধাপ ৪ / ৪"
      ,"Round 1: Initial Stances & Champion Pitches": "ধাপ ১: প্রাথমিক মতামত ও সেরা পছন্দ"
      ,"Round 2: Cross-Fire Debate & Counter-Attacks": "ধাপ ২: পাল্টাপাল্টি বিতর্ক ও জবাব"
      ,"Round 3: Multi-Criteria Decision Scoreboard": "ধাপ ৩: বহুমাপক সিদ্ধান্ত স্কোরবোর্ড"
      ,"Round 4: Grand Arbiter Consensus & Verdict": "ধাপ ৪: প্রধান বিচারকের সিদ্ধান্ত"
      ,"Drag the priority sliders or select a profile below. Scores and rankings re-calculate in real time!": "অগ্রাধিকারের স্লাইডার সরান বা একটি প্রোফাইল বেছে নিন। স্কোর ও র‍্যাঙ্কিং সঙ্গে সঙ্গে বদলাবে!"
      ,"Final Decision": "চূড়ান্ত সিদ্ধান্ত"
      ,"Ready to share or archive this decision? Export the full brief.": "সিদ্ধান্তটি শেয়ার বা সংরক্ষণ করতে চান? সম্পূর্ণ প্রতিবেদন রপ্তানি করুন।"
      ,"📥 Export Executive Decision Brief": "📥 সিদ্ধান্তের প্রতিবেদন রপ্তানি করুন"
      ,"What decision are you trying to make?": "আপনি কোন সিদ্ধান্ত নিতে চাইছেন?"
      ,"Budget or Primary Constraint": "বাজেট বা প্রধান সীমা"
      ,"Customer Message / Claim": "গ্রাহকের বার্তা / দাবি"
      ,"Waiting Time (Hours)": "অপেক্ষার সময় (ঘণ্টা)"
      ,"Customer Conversation Transcript": "গ্রাহকের কথোপকথনের বিবরণ"
      ,"Send": "পাঠান"
      ,"Change language": "ভাষা বদলান"
      ,"Auto-detect": "স্বয়ংক্রিয়ভাবে শনাক্ত করুন"
      ,"Best Laptop Under ₹55,000 for Coding, Battery Life & Entertainment": "কোডিং, ব্যাটারি ও বিনোদনের জন্য ₹৫৫,০০০-এর মধ্যে সেরা ল্যাপটপ"
      ,"A software engineering student / developer needs a reliable machine under ₹55,000 for multi-tab coding (VS Code, Docker, Node.js), long battery endurance on campus, and a vibrant display for entertainment and media streaming.": "একজন সফটওয়্যার শিক্ষার্থী বা ডেভলপারের ₹৫৫,০০০-এর মধ্যে এমন নির্ভরযোগ্য ল্যাপটপ দরকার, যা একাধিক ট্যাবে কোডিং, দীর্ঘ ব্যাটারি এবং বিনোদনের জন্য ভালো ডিসপ্লে দিতে পারে।"
      ,"Comparing leading options for computer science students and developers balancing multi-tab compilation, campus battery endurance, and entertainment.": "কম্পিউটার বিজ্ঞানের শিক্ষার্থী ও ডেভেলপারদের জন্য একাধিক ট্যাবে কাজ, দীর্ঘ ব্যাটারি এবং বিনোদনের উপযোগী শীর্ষ বিকল্পগুলির তুলনা।"
      ,"5 AI Agents Active": "৫টি এআই এজেন্ট সক্রিয়"
      ,"Specialized Rankings": "বিশেষ র‍্যাঙ্কিং"
      ,"Heated Rebuttals & Clashes": "তীব্র পাল্টা যুক্তি ও বিতর্ক"
      ,"Live Interactive Tuner": "ইন্টার‌্যাকটিভ লাইভ স্কোর"
      ,"Agent's Top 3 Rankings": "এজেন্টের সেরা ৩টি পছন্দ"
      ,"Champion:": "সেরা পছন্দ:"
      ,"Weighted Score": "ওজনযুক্ত স্কোর"
      ,"Cost": "খরচ"
      ,"Power": "ক্ষমতা"
      ,"Build": "গঠন"
      ,"Safety": "নিরাপত্তা"
      ,"Price": "দাম"
      ,"Rank / Score": "স্থান / স্কোর"
      ,"Durability": "স্থায়িত্ব"
      ,"Ergonomics": "ব্যবহারের স্বাচ্ছন্দ্য"
      ,"Risk": "ঝুঁকি"
      ,"Reset": "রিসেট"
    },
    te: {
      "AI DECISION BATTLE": "ఏఐ నిర్ణయ పోటీ",
      "Multi-Agent Support Arena": "బహుళ ఏజెంట్ సహాయ వేదిక",
      "Support Chat": "సహాయ చాట్",
      "Document Analyser": "పత్ర విశ్లేషణ",
      "Support Tickets": "సహాయ టికెట్లు",
      "Guide": "మార్గదర్శి",
      "New Battle": "కొత్త పోటీ",
      "Export": "ఎగుమతి",
      "Website language": "వెబ్‌సైట్ భాష",
      "THE AI COMBATANTS": "ఏఐ పోటీదారులు",
      "Agent Stand & Pitches": "ఏజెంట్ల అభిప్రాయాలు",
      "Specialized Rankings": "ప్రత్యేక ర్యాంకులు",
      "Cross-Fire Debate": "పరస్పర చర్చ",
      "Multi-Criteria Scoreboard": "బహుళ ప్రమాణాల స్కోర్‌బోర్డ్",
      "Grand Arbiter Verdict": "ప్రధాన న్యాయనిర్ణేత తీర్పు",
      "Synthesis & Winner": "సారాంశం మరియు విజేత",
      "Round 1": "దశ 1",
      "Round 2": "దశ 2",
      "Round 3": "దశ 3",
      "Round 4": "దశ 4",
      "Decision Arena": "నిర్ణయ వేదిక",
      "Access Portal": "ప్రవేశ ద్వారం",
      "Online": "ఆన్‌లైన్",
      "Stop Guessing.": "ఊహించడం ఆపండి.",
      "Let 5 AI Agents Battle It Out.": "5 ఏఐ ఏజెంట్లను పోల్చి చూడండి.",
      "MULTI-AGENT DECISION ENGINE": "బహుళ ఏజెంట్ నిర్ణయ వ్యవస్థ",
      "🥊 Cross-Fire Debates": "🥊 పరస్పర చర్చలు",
      "⚖️ Live AHP Sliders": "⚖️ లైవ్ AHP స్లైడర్లు",
      "🏆 Arbiter Synthesis": "🏆 న్యాయనిర్ణేత సారాంశం",
      "POWERED BY MULTI-CRITERIA DECISION ANALYSIS (MCDA)": "బహుళ ప్రమాణాల నిర్ణయ విశ్లేషణ (MCDA) ఆధారితం",
      "LOCAL PRIVATE ACCESS": "స్థానిక ప్రైవేట్ ప్రవేశం",
      "Sign In": "సైన్ ఇన్",
      "Create Account": "ఖాతా సృష్టించండి",
      "Reset Password": "పాస్‌వర్డ్ రీసెట్ చేయండి",
      "Username": "వినియోగదారు పేరు",
      "e.g. naveen": "ఉదా. naveen",
      "Password": "పాస్‌వర్డ్",
      "Your password": "మీ పాస్‌వర్డ్",
      "Show password": "పాస్‌వర్డ్ చూపించు",
      "Sign in to Battle Arena": "నిర్ణయ వేదికలో సైన్ ఇన్ చేయండి",
      "CURRENT ACTIVE SESSION": "ప్రస్తుతం క్రియాశీల సెషన్",
      "Enter Decision Arena": "నిర్ణయ వేదికలోకి ప్రవేశించండి",
      "Sign Out / Switch User": "సైన్ అవుట్ / వినియోగదారుని మార్చండి",
      "ARENA GATEWAY": "వేదిక ప్రవేశ ద్వారం",
      "Launch directly as guest or sign in with your local account.": "అతిథిగా నేరుగా ప్రవేశించండి లేదా మీ ఖాతాతో సైన్ ఇన్ చేయండి.",
      "Instant Demo Access (Guest Pass)": "తక్షణ డెమో ప్రవేశం (అతిథి)",
      "No registration needed · 1-click launch": "నమోదు అవసరం లేదు · ఒక్క క్లిక్‌తో ప్రవేశం",
      "Quick fill:": "త్వరగా నింపండి:",
      "OR ACCOUNT ACCESS": "లేదా ఖాతాతో ప్రవేశించండి",
      "Need help? Pre-configured account: username": "సహాయం కావాలా? ముందే ఉన్న ఖాతా: వినియోగదారు పేరు",
      "Session Protected": "సెషన్ సురక్షితం",
      "Cancel": "రద్దు",
      "Close modal": "విండో మూసివేయండి",
      "AI Decision Battle · Multi-Agent Decision Platform": "ఏఐ నిర్ణయ పోటీ · బహుళ ఏజెంట్ నిర్ణయ వేదిక",
      "Enter AI Decision Battle Arena · Authentication": "ఏఐ నిర్ణయ వేదికలోకి ప్రవేశించండి · లాగిన్"
      ,"Tech & Gadgets": "సాంకేతికత మరియు గాడ్జెట్‌లు"
      ,"Budget: ₹55,000": "బడ్జెట్: ₹55,000"
      ,"Contenders": "ఎంపికలు"
      ,"AI Agents": "ఏఐ ఏజెంట్లు"
      ,"Battle Rounds": "పోటీ దశలు"
      ,"Each agent evaluates candidates through their unique philosophy and specialized weighting.": "ప్రతి ఏజెంట్ తన ప్రత్యేక దృక్పథం మరియు ప్రాధాన్యతలతో ఎంపికలను అంచనా వేస్తుంది."
      ,"✨ Click any agent to view their pick": "✨ ఏజెంట్ ఎంపికను చూడటానికి దానిపై క్లిక్ చేయండి"
      ,"Every AI agent examines the options based on their specialized priorities and crowns their individual champion.": "ప్రతి ఏఐ ఏజెంట్ తన ప్రాధాన్యతల ప్రకారం ఎంపికలను పరిశీలించి తన ఉత్తమ ఎంపికను నిర్ణయిస్తుంది."
      ,"Stage 1 of 4": "దశ 1 / 4"
      ,"Stage 2 of 4": "దశ 2 / 4"
      ,"Stage 3 of 4": "దశ 3 / 4"
      ,"Stage 4 of 4": "దశ 4 / 4"
      ,"Round 1: Initial Stances & Champion Pitches": "దశ 1: ప్రారంభ అభిప్రాయాలు మరియు ఉత్తమ ఎంపికలు"
      ,"Round 2: Cross-Fire Debate & Counter-Attacks": "దశ 2: పరస్పర చర్చ మరియు ప్రతివాదాలు"
      ,"Round 3: Multi-Criteria Decision Scoreboard": "దశ 3: బహుళ ప్రమాణాల నిర్ణయ స్కోర్‌బోర్డ్"
      ,"Round 4: Grand Arbiter Consensus & Verdict": "దశ 4: ప్రధాన న్యాయనిర్ణేత నిర్ణయం"
      ,"Drag the priority sliders or select a profile below. Scores and rankings re-calculate in real time!": "ప్రాధాన్యత స్లైడర్లను మార్చండి లేదా ప్రొఫైల్ ఎంచుకోండి. స్కోర్లు వెంటనే మారుతాయి!"
      ,"Final Decision": "తుది నిర్ణయం"
      ,"Ready to share or archive this decision? Export the full brief.": "ఈ నిర్ణయాన్ని పంచుకోవాలా లేదా భద్రపరచాలా? పూర్తి నివేదికను ఎగుమతి చేయండి."
      ,"📥 Export Executive Decision Brief": "📥 నిర్ణయ నివేదికను ఎగుమతి చేయండి"
      ,"What decision are you trying to make?": "మీరు ఏ నిర్ణయం తీసుకోవాలనుకుంటున్నారు?"
      ,"Budget or Primary Constraint": "బడ్జెట్ లేదా ప్రధాన పరిమితి"
      ,"Customer Message / Claim": "వినియోగదారు సందేశం / అభ్యర్థన"
      ,"Waiting Time (Hours)": "వేచి ఉన్న సమయం (గంటలు)"
      ,"Customer Conversation Transcript": "వినియోగదారుతో సంభాషణ వివరాలు"
      ,"Send": "పంపండి"
      ,"Change language": "భాష మార్చండి"
      ,"Auto-detect": "ఆటో గుర్తింపు"
      ,"Best Laptop Under ₹55,000 for Coding, Battery Life & Entertainment": "కోడింగ్, బ్యాటరీ మరియు వినోదం కోసం ₹55,000 లోపు ఉత్తమ ల్యాప్‌టాప్"
      ,"A software engineering student / developer needs a reliable machine under ₹55,000 for multi-tab coding (VS Code, Docker, Node.js), long battery endurance on campus, and a vibrant display for entertainment and media streaming.": "సాఫ్ట్‌వేర్ విద్యార్థి లేదా డెవలపర్‌కు ₹55,000 లోపు నమ్మకమైన ల్యాప్‌టాప్ అవసరం. అది కోడింగ్, ఎక్కువ బ్యాటరీ సమయం మరియు వినోదానికి మంచి డిస్‌ప్లే అందించాలి."
      ,"Comparing leading options for computer science students and developers balancing multi-tab compilation, campus battery endurance, and entertainment.": "కంప్యూటర్ విద్యార్థులు మరియు డెవలపర్ల కోసం కోడింగ్, బ్యాటరీ మరియు వినోదానికి అనువైన ప్రముఖ ఎంపికల పోలిక."
      ,"5 AI Agents Active": "5 ఏఐ ఏజెంట్లు క్రియాశీలం"
      ,"Specialized Rankings": "ప్రత్యేక ర్యాంకులు"
      ,"Heated Rebuttals & Clashes": "తీవ్రమైన ప్రతివాదాలు మరియు చర్చలు"
      ,"Live Interactive Tuner": "లైవ్ ఇంటరాక్టివ్ స్కోర్"
      ,"Agent's Top 3 Rankings": "ఏజెంట్ యొక్క టాప్ 3 ఎంపికలు"
      ,"Champion:": "ఉత్తమ ఎంపిక:"
      ,"Weighted Score": "బరువు ఆధారిత స్కోరు"
      ,"Cost": "ఖర్చు"
      ,"Power": "శక్తి"
      ,"Build": "నిర్మాణం"
      ,"Safety": "భద్రత"
      ,"Price": "ధర"
      ,"Rank / Score": "ర్యాంక్ / స్కోరు"
      ,"Durability": "మన్నిక"
      ,"Ergonomics": "వాడుక సౌలభ్యం"
      ,"Risk": "ప్రమాదం"
      ,"Reset": "రీసెట్"
    },
    mr: {
      "AI DECISION BATTLE": "एआय निर्णय सामना",
      "Multi-Agent Support Arena": "मल्टी-एजंट सहाय्य मंच",
      "Support Chat": "सहाय्य चॅट",
      "Document Analyser": "दस्तऐवज विश्लेषक",
      "Support Tickets": "सहाय्य तिकिटे",
      "Guide": "मार्गदर्शक",
      "New Battle": "नवीन सामना",
      "Export": "निर्यात",
      "Website language": "वेबसाइटची भाषा",
      "THE AI COMBATANTS": "एआय स्पर्धक",
      "Agent Stand & Pitches": "एजंटची मते आणि युक्तिवाद",
      "Specialized Rankings": "विशेष क्रमवारी",
      "Cross-Fire Debate": "परस्पर चर्चा",
      "Multi-Criteria Scoreboard": "बहु-निकष गुणफलक",
      "Grand Arbiter Verdict": "मुख्य परीक्षकांचा निकाल",
      "Synthesis & Winner": "सारांश आणि विजेता",
      "Round 1": "फेरी १",
      "Round 2": "फेरी २",
      "Round 3": "फेरी ३",
      "Round 4": "फेरी ४",
      "Decision Arena": "निर्णय मंच",
      "Access Portal": "प्रवेशद्वार",
      "Online": "ऑनलाइन",
      "Stop Guessing.": "अंदाज बांधणे थांबवा.",
      "Let 5 AI Agents Battle It Out.": "५ एआय एजंटना तुलना करू द्या.",
      "MULTI-AGENT DECISION ENGINE": "मल्टी-एजंट निर्णय प्रणाली",
      "🥊 Cross-Fire Debates": "🥊 परस्पर चर्चा",
      "⚖️ Live AHP Sliders": "⚖️ थेट AHP स्लायडर",
      "🏆 Arbiter Synthesis": "🏆 परीक्षकांचा सारांश",
      "POWERED BY MULTI-CRITERIA DECISION ANALYSIS (MCDA)": "बहु-निकष निर्णय विश्लेषणावर (MCDA) आधारित",
      "LOCAL PRIVATE ACCESS": "स्थानिक खाजगी प्रवेश",
      "Sign In": "साइन इन",
      "Create Account": "खाते तयार करा",
      "Reset Password": "पासवर्ड रीसेट करा",
      "Username": "वापरकर्तानाव",
      "e.g. naveen": "उदा. naveen",
      "Password": "पासवर्ड",
      "Your password": "तुमचा पासवर्ड",
      "Show password": "पासवर्ड दाखवा",
      "Sign in to Battle Arena": "निर्णय मंचावर साइन इन करा",
      "CURRENT ACTIVE SESSION": "सध्याचे सक्रिय सत्र",
      "Enter Decision Arena": "निर्णय मंचात प्रवेश करा",
      "Sign Out / Switch User": "साइन आउट / वापरकर्ता बदला",
      "ARENA GATEWAY": "मंचाचे प्रवेशद्वार",
      "Launch directly as guest or sign in with your local account.": "पाहुणे म्हणून थेट प्रवेश करा किंवा स्थानिक खात्यातून साइन इन करा.",
      "Instant Demo Access (Guest Pass)": "तात्काळ डेमो प्रवेश (पाहुणे)",
      "No registration needed · 1-click launch": "नोंदणीची गरज नाही · एका क्लिकमध्ये प्रवेश",
      "Quick fill:": "जलद भरा:",
      "OR ACCOUNT ACCESS": "किंवा खात्यातून प्रवेश करा",
      "Need help? Pre-configured account: username": "मदत हवी? तयार खाते: वापरकर्तानाव",
      "Session Protected": "सत्र सुरक्षित",
      "Cancel": "रद्द करा",
      "Close modal": "विंडो बंद करा",
      "AI Decision Battle · Multi-Agent Decision Platform": "एआय निर्णय सामना · मल्टी-एजंट निर्णय मंच",
      "Enter AI Decision Battle Arena · Authentication": "एआय निर्णय मंचात प्रवेश · लॉगिन"
      ,"Tech & Gadgets": "तंत्रज्ञान आणि गॅजेट्स"
      ,"Budget: ₹55,000": "बजेट: ₹55,000"
      ,"Contenders": "पर्याय"
      ,"AI Agents": "एआय एजंट"
      ,"Battle Rounds": "सामन्याच्या फेऱ्या"
      ,"Each agent evaluates candidates through their unique philosophy and specialized weighting.": "प्रत्येक एजंट स्वतःच्या दृष्टिकोनातून आणि प्राधान्यांनुसार पर्यायांचे मूल्यांकन करतो."
      ,"✨ Click any agent to view their pick": "✨ निवड पाहण्यासाठी कोणत्याही एजंटवर क्लिक करा"
      ,"Every AI agent examines the options based on their specialized priorities and crowns their individual champion.": "प्रत्येक एआय एजंट आपल्या प्राधान्यांनुसार पर्याय तपासून सर्वोत्तम पर्याय निवडतो."
      ,"Stage 1 of 4": "फेरी १ / ४"
      ,"Stage 2 of 4": "फेरी २ / ४"
      ,"Stage 3 of 4": "फेरी ३ / ४"
      ,"Stage 4 of 4": "फेरी ४ / ४"
      ,"Round 1: Initial Stances & Champion Pitches": "फेरी १: सुरुवातीची मते आणि सर्वोत्तम निवड"
      ,"Round 2: Cross-Fire Debate & Counter-Attacks": "फेरी २: परस्पर चर्चा आणि प्रतिवाद"
      ,"Round 3: Multi-Criteria Decision Scoreboard": "फेरी ३: बहु-निकष निर्णय गुणफलक"
      ,"Round 4: Grand Arbiter Consensus & Verdict": "फेरी ४: मुख्य परीक्षकांचा निर्णय"
      ,"Drag the priority sliders or select a profile below. Scores and rankings re-calculate in real time!": "प्राधान्य स्लायडर बदला किंवा प्रोफाइल निवडा. गुण आणि क्रमवारी लगेच बदलेल!"
      ,"Final Decision": "अंतिम निर्णय"
      ,"Ready to share or archive this decision? Export the full brief.": "हा निर्णय शेअर किंवा जतन करायचा आहे? संपूर्ण अहवाल निर्यात करा."
      ,"📥 Export Executive Decision Brief": "📥 निर्णय अहवाल निर्यात करा"
      ,"What decision are you trying to make?": "तुम्हाला कोणता निर्णय घ्यायचा आहे?"
      ,"Budget or Primary Constraint": "बजेट किंवा मुख्य मर्यादा"
      ,"Customer Message / Claim": "ग्राहकाचा संदेश / दावा"
      ,"Waiting Time (Hours)": "प्रतीक्षा वेळ (तास)"
      ,"Customer Conversation Transcript": "ग्राहक संभाषणाचा तपशील"
      ,"Send": "पाठवा"
      ,"Change language": "भाषा बदला"
      ,"Auto-detect": "स्वयंचलित ओळख"
      ,"Best Laptop Under ₹55,000 for Coding, Battery Life & Entertainment": "कोडिंग, बॅटरी आणि मनोरंजनासाठी ₹55,000 पर्यंतचा सर्वोत्तम लॅपटॉप"
      ,"A software engineering student / developer needs a reliable machine under ₹55,000 for multi-tab coding (VS Code, Docker, Node.js), long battery endurance on campus, and a vibrant display for entertainment and media streaming.": "सॉफ्टवेअर विद्यार्थी किंवा डेव्हलपरला ₹55,000 च्या आत कोडिंग, दीर्घ बॅटरी आणि मनोरंजनासाठी उत्तम स्क्रीन असलेला विश्वासार्ह लॅपटॉप हवा."
      ,"Comparing leading options for computer science students and developers balancing multi-tab compilation, campus battery endurance, and entertainment.": "संगणक विज्ञानाचे विद्यार्थी आणि डेव्हलपर यांच्यासाठी कोडिंग, बॅटरी आणि मनोरंजनाचा समतोल राखणाऱ्या पर्यायांची तुलना."
      ,"5 AI Agents Active": "५ एआय एजंट सक्रिय"
      ,"Specialized Rankings": "विशेष क्रमवारी"
      ,"Heated Rebuttals & Clashes": "तीव्र प्रतिवाद आणि चर्चा"
      ,"Live Interactive Tuner": "थेट परस्पर गुणफलक"
      ,"Agent's Top 3 Rankings": "एजंटचे सर्वोत्तम ३ पर्याय"
      ,"Champion:": "सर्वोत्तम निवड:"
      ,"Weighted Score": "भारित गुण"
      ,"Cost": "खर्च"
      ,"Power": "शक्ती"
      ,"Build": "बांधणी"
      ,"Safety": "सुरक्षा"
      ,"Price": "किंमत"
      ,"Rank / Score": "क्रमांक / गुण"
      ,"Durability": "टिकाऊपणा"
      ,"Ergonomics": "वापरण्याची सोय"
      ,"Risk": "जोखीम"
      ,"Reset": "रीसेट"
    },
    ta: {
      "AI DECISION BATTLE": "AI முடிவுப் போட்டி",
      "Multi-Agent Support Arena": "பல முகவர் ஆதரவு அரங்கம்",
      "Support Chat": "ஆதரவு உரையாடல்",
      "Document Analyser": "ஆவண பகுப்பாய்வி",
      "Support Tickets": "ஆதரவு கோரிக்கைகள்",
      "Guide": "வழிகாட்டி",
      "New Battle": "புதிய போட்டி",
      "Export": "ஏற்றுமதி",
      "Website language": "இணையதள மொழி",
      "THE AI COMBATANTS": "AI போட்டியாளர்கள்",
      "Agent Stand & Pitches": "முகவர்களின் கருத்துகள்",
      "Specialized Rankings": "சிறப்புத் தரவரிசை",
      "Cross-Fire Debate": "எதிர்வாதம்",
      "Multi-Criteria Scoreboard": "பல அளவுகோல் மதிப்பெண் பலகை",
      "Grand Arbiter Verdict": "தலைமை நடுவரின் தீர்ப்பு",
      "Synthesis & Winner": "சுருக்கமும் வெற்றியாளரும்",
      "Round 1": "சுற்று 1",
      "Round 2": "சுற்று 2",
      "Round 3": "சுற்று 3",
      "Round 4": "சுற்று 4",
      "Decision Arena": "முடிவு அரங்கம்",
      "Access Portal": "நுழைவாயில்",
      "Online": "இணையத்தில்",
      "Stop Guessing.": "ஊகிப்பதை நிறுத்துங்கள்.",
      "Let 5 AI Agents Battle It Out.": "5 AI முகவர்களை ஒப்பிடுங்கள்.",
      "MULTI-AGENT DECISION ENGINE": "பல முகவர் முடிவு அமைப்பு",
      "🥊 Cross-Fire Debates": "🥊 எதிர்வாதங்கள்",
      "⚖️ Live AHP Sliders": "⚖️ நேரடி AHP ஸ்லைடர்கள்",
      "🏆 Arbiter Synthesis": "🏆 நடுவரின் சுருக்கம்",
      "POWERED BY MULTI-CRITERIA DECISION ANALYSIS (MCDA)": "பல அளவுகோல் முடிவு பகுப்பாய்வால் (MCDA) இயக்கப்படுகிறது",
      "LOCAL PRIVATE ACCESS": "உள்ளூர் தனிப்பட்ட அணுகல்",
      "Sign In": "உள்நுழை",
      "Create Account": "கணக்கை உருவாக்கு",
      "Reset Password": "கடவுச்சொல்லை மீட்டமை",
      "Username": "பயனர்பெயர்",
      "e.g. naveen": "எ.கா. naveen",
      "Password": "கடவுச்சொல்",
      "Your password": "உங்கள் கடவுச்சொல்",
      "Show password": "கடவுச்சொல்லைக் காட்டு",
      "Sign in to Battle Arena": "முடிவு அரங்கில் உள்நுழைக",
      "CURRENT ACTIVE SESSION": "தற்போதைய செயலில் உள்ள அமர்வு",
      "Enter Decision Arena": "முடிவு அரங்கிற்குள் நுழைக",
      "Sign Out / Switch User": "வெளியேறு / பயனரை மாற்று",
      "ARENA GATEWAY": "அரங்க நுழைவாயில்",
      "Launch directly as guest or sign in with your local account.": "விருந்தினராக நேரடியாக நுழையுங்கள் அல்லது உங்கள் கணக்கில் உள்நுழையுங்கள்.",
      "Instant Demo Access (Guest Pass)": "உடனடி விளக்க அணுகல் (விருந்தினர்)",
      "No registration needed · 1-click launch": "பதிவு தேவையில்லை · ஒரே கிளிக்கில் நுழையலாம்",
      "Quick fill:": "விரைவாக நிரப்புக:",
      "OR ACCOUNT ACCESS": "அல்லது கணக்கு வழியாக நுழைக",
      "Need help? Pre-configured account: username": "உதவி தேவையா? முன்பே அமைத்த கணக்கு: பயனர்பெயர்",
      "Session Protected": "அமர்வு பாதுகாக்கப்பட்டது",
      "Cancel": "ரத்து செய்",
      "Close modal": "சாளரத்தை மூடு",
      "AI Decision Battle · Multi-Agent Decision Platform": "AI முடிவுப் போட்டி · பல முகவர் முடிவு தளம்",
      "Enter AI Decision Battle Arena · Authentication": "AI முடிவு அரங்கில் நுழைக · உள்நுழைவு"
      ,"Tech & Gadgets": "தொழில்நுட்பம் மற்றும் சாதனங்கள்"
      ,"Budget: ₹55,000": "பட்ஜெட்: ₹55,000"
      ,"Contenders": "விருப்பங்கள்"
      ,"AI Agents": "AI முகவர்கள்"
      ,"Battle Rounds": "போட்டிச் சுற்றுகள்"
      ,"Each agent evaluates candidates through their unique philosophy and specialized weighting.": "ஒவ்வொரு முகவரும் தனித்த பார்வை மற்றும் முன்னுரிமைகளின் அடிப்படையில் விருப்பங்களை மதிப்பிடுகிறது."
      ,"✨ Click any agent to view their pick": "✨ தேர்வைக் காண முகவரைத் தேர்ந்தெடுக்கவும்"
      ,"Every AI agent examines the options based on their specialized priorities and crowns their individual champion.": "ஒவ்வொரு AI முகவரும் தனது முன்னுரிமைகளின் அடிப்படையில் விருப்பங்களை ஆய்ந்து சிறந்ததைத் தேர்ந்தெடுக்கிறது."
      ,"Stage 1 of 4": "சுற்று 1 / 4"
      ,"Stage 2 of 4": "சுற்று 2 / 4"
      ,"Stage 3 of 4": "சுற்று 3 / 4"
      ,"Stage 4 of 4": "சுற்று 4 / 4"
      ,"Round 1: Initial Stances & Champion Pitches": "சுற்று 1: தொடக்கக் கருத்துகள் மற்றும் சிறந்த தேர்வுகள்"
      ,"Round 2: Cross-Fire Debate & Counter-Attacks": "சுற்று 2: எதிர்வாதங்கள் மற்றும் மறுப்புகள்"
      ,"Round 3: Multi-Criteria Decision Scoreboard": "சுற்று 3: பல அளவுகோல் முடிவு மதிப்பெண் பலகை"
      ,"Round 4: Grand Arbiter Consensus & Verdict": "சுற்று 4: தலைமை நடுவரின் முடிவு"
      ,"Drag the priority sliders or select a profile below. Scores and rankings re-calculate in real time!": "முன்னுரிமை ஸ்லைடர்களை மாற்றவும் அல்லது சுயவிவரத்தைத் தேர்ந்தெடுக்கவும். மதிப்பெண்கள் உடனே மாறும்!"
      ,"Final Decision": "இறுதி முடிவு"
      ,"Ready to share or archive this decision? Export the full brief.": "இந்த முடிவைப் பகிரவோ சேமிக்கவோ வேண்டுமா? முழு அறிக்கையையும் ஏற்றுமதி செய்யுங்கள்."
      ,"📥 Export Executive Decision Brief": "📥 முடிவு அறிக்கையை ஏற்றுமதி செய்"
      ,"What decision are you trying to make?": "நீங்கள் எடுக்க விரும்பும் முடிவு என்ன?"
      ,"Budget or Primary Constraint": "பட்ஜெட் அல்லது முதன்மைக் கட்டுப்பாடு"
      ,"Customer Message / Claim": "வாடிக்கையாளர் செய்தி / கோரிக்கை"
      ,"Waiting Time (Hours)": "காத்திருப்பு நேரம் (மணிநேரம்)"
      ,"Customer Conversation Transcript": "வாடிக்கையாளர் உரையாடல் விவரம்"
      ,"Send": "அனுப்பு"
      ,"Change language": "மொழியை மாற்று"
      ,"Auto-detect": "தானாகக் கண்டறி"
      ,"Best Laptop Under ₹55,000 for Coding, Battery Life & Entertainment": "கோடிங், பேட்டரி மற்றும் பொழுதுபோக்கிற்கு ₹55,000-க்குள் சிறந்த மடிக்கணினி"
      ,"A software engineering student / developer needs a reliable machine under ₹55,000 for multi-tab coding (VS Code, Docker, Node.js), long battery endurance on campus, and a vibrant display for entertainment and media streaming.": "மென்பொருள் மாணவர் அல்லது உருவாக்குநருக்கு கோடிங், நீண்ட பேட்டரி மற்றும் பொழுதுபோக்கிற்கான திரையுடன் ₹55,000-க்குள் நம்பகமான மடிக்கணினி தேவை."
      ,"Comparing leading options for computer science students and developers balancing multi-tab compilation, campus battery endurance, and entertainment.": "கோடிங், நீண்ட பேட்டரி மற்றும் பொழுதுபோக்கிற்கு ஏற்ற முன்னணி மடிக்கணினி விருப்பங்களின் ஒப்பீடு."
      ,"5 AI Agents Active": "5 AI முகவர்கள் செயல்பாட்டில்"
      ,"Specialized Rankings": "சிறப்புத் தரவரிசை"
      ,"Heated Rebuttals & Clashes": "கடுமையான மறுப்புகளும் விவாதங்களும்"
      ,"Live Interactive Tuner": "நேரடி மதிப்பீடு"
      ,"Agent's Top 3 Rankings": "முகவரின் சிறந்த 3 தேர்வுகள்"
      ,"Champion:": "சிறந்த தேர்வு:"
      ,"Weighted Score": "எடையிட்ட மதிப்பெண்"
      ,"Cost": "செலவு"
      ,"Power": "செயல்திறன்"
      ,"Build": "உருவாக்கம்"
      ,"Safety": "பாதுகாப்பு"
      ,"Price": "விலை"
      ,"Rank / Score": "தரவரிசை / மதிப்பெண்"
      ,"Durability": "நீடித்த தன்மை"
      ,"Ergonomics": "பயன்பாட்டு வசதி"
      ,"Risk": "ஆபத்து"
      ,"Reset": "மீட்டமை"
    },
    ur: {
      "AI DECISION BATTLE": "اے آئی فیصلہ مقابلہ",
      "Multi-Agent Support Arena": "ملٹی ایجنٹ معاونت کا میدان",
      "Support Chat": "معاونتی چیٹ",
      "Document Analyser": "دستاویز کا تجزیہ",
      "Support Tickets": "معاونتی ٹکٹس",
      "Guide": "رہنما",
      "New Battle": "نیا مقابلہ",
      "Export": "برآمد",
      "Website language": "ویب سائٹ کی زبان",
      "THE AI COMBATANTS": "اے آئی حریف",
      "Agent Stand & Pitches": "ایجنٹس کی آرا",
      "Specialized Rankings": "خصوصی درجہ بندی",
      "Cross-Fire Debate": "باہمی بحث",
      "Multi-Criteria Scoreboard": "کثیر معیاری اسکور بورڈ",
      "Grand Arbiter Verdict": "مرکزی ثالث کا فیصلہ",
      "Synthesis & Winner": "خلاصہ اور فاتح",
      "Round 1": "مرحلہ ۱",
      "Round 2": "مرحلہ ۲",
      "Round 3": "مرحلہ ۳",
      "Round 4": "مرحلہ ۴",
      "Decision Arena": "فیصلہ میدان",
      "Access Portal": "داخلے کا پورٹل",
      "Online": "آن لائن",
      "Stop Guessing.": "اندازے لگانا چھوڑیں۔",
      "Let 5 AI Agents Battle It Out.": "۵ اے آئی ایجنٹس کو مقابلہ کرنے دیں۔",
      "MULTI-AGENT DECISION ENGINE": "ملٹی ایجنٹ فیصلہ نظام",
      "🥊 Cross-Fire Debates": "🥊 باہمی مباحثے",
      "⚖️ Live AHP Sliders": "⚖️ لائیو AHP سلائیڈرز",
      "🏆 Arbiter Synthesis": "🏆 ثالث کا خلاصہ",
      "POWERED BY MULTI-CRITERIA DECISION ANALYSIS (MCDA)": "کثیر معیاری فیصلہ جاتی تجزیے (MCDA) سے تقویت یافتہ",
      "LOCAL PRIVATE ACCESS": "مقامی نجی رسائی",
      "Sign In": "سائن اِن",
      "Create Account": "اکاؤنٹ بنائیں",
      "Reset Password": "پاس ورڈ ری سیٹ کریں",
      "Username": "صارف نام",
      "e.g. naveen": "مثلاً naveen",
      "Password": "پاس ورڈ",
      "Your password": "آپ کا پاس ورڈ",
      "Show password": "پاس ورڈ دکھائیں",
      "Sign in to Battle Arena": "فیصلہ میدان میں سائن اِن کریں",
      "CURRENT ACTIVE SESSION": "موجودہ فعال سیشن",
      "Enter Decision Arena": "فیصلہ میدان میں داخل ہوں",
      "Sign Out / Switch User": "سائن آؤٹ / صارف تبدیل کریں",
      "ARENA GATEWAY": "میدان کا داخلی راستہ",
      "Launch directly as guest or sign in with your local account.": "مہمان کے طور پر داخل ہوں یا اپنے اکاؤنٹ میں سائن اِن کریں۔",
      "Instant Demo Access (Guest Pass)": "فوری ڈیمو رسائی (مہمان)",
      "No registration needed · 1-click launch": "رجسٹریشن کی ضرورت نہیں · ایک کلک میں داخلہ",
      "Quick fill:": "فوری بھریں:",
      "OR ACCOUNT ACCESS": "یا اکاؤنٹ کے ذریعے داخل ہوں",
      "Need help? Pre-configured account: username": "مدد چاہیے؟ پہلے سے موجود اکاؤنٹ: صارف نام",
      "Session Protected": "سیشن محفوظ ہے",
      "Cancel": "منسوخ",
      "Close modal": "ونڈو بند کریں",
      "AI Decision Battle · Multi-Agent Decision Platform": "اے آئی فیصلہ مقابلہ · ملٹی ایجنٹ فیصلہ پلیٹ فارم",
      "Enter AI Decision Battle Arena · Authentication": "اے آئی فیصلہ میدان میں داخل ہوں · لاگ اِن"
      ,"Tech & Gadgets": "ٹیکنالوجی اور گیجٹس"
      ,"Budget: ₹55,000": "بجٹ: ₹55,000"
      ,"Contenders": "اختیارات"
      ,"AI Agents": "اے آئی ایجنٹس"
      ,"Battle Rounds": "مقابلے کے مراحل"
      ,"Each agent evaluates candidates through their unique philosophy and specialized weighting.": "ہر ایجنٹ اپنے منفرد نقطۂ نظر اور ترجیحات کے مطابق اختیارات کا جائزہ لیتا ہے۔"
      ,"✨ Click any agent to view their pick": "✨ انتخاب دیکھنے کے لیے کسی ایجنٹ پر کلک کریں"
      ,"Every AI agent examines the options based on their specialized priorities and crowns their individual champion.": "ہر اے آئی ایجنٹ اپنی ترجیحات کے مطابق اختیارات کا جائزہ لے کر بہترین انتخاب کرتا ہے۔"
      ,"Stage 1 of 4": "مرحلہ ۱ / ۴"
      ,"Stage 2 of 4": "مرحلہ ۲ / ۴"
      ,"Stage 3 of 4": "مرحلہ ۳ / ۴"
      ,"Stage 4 of 4": "مرحلہ ۴ / ۴"
      ,"Round 1: Initial Stances & Champion Pitches": "مرحلہ ۱: ابتدائی آرا اور بہترین انتخاب"
      ,"Round 2: Cross-Fire Debate & Counter-Attacks": "مرحلہ ۲: باہمی بحث اور جوابی دلائل"
      ,"Round 3: Multi-Criteria Decision Scoreboard": "مرحلہ ۳: کثیر معیاری فیصلہ اسکور بورڈ"
      ,"Round 4: Grand Arbiter Consensus & Verdict": "مرحلہ ۴: مرکزی ثالث کا فیصلہ"
      ,"Drag the priority sliders or select a profile below. Scores and rankings re-calculate in real time!": "ترجیحات کے سلائیڈرز بدلیں یا پروفائل منتخب کریں۔ اسکور اور درجہ بندی فوراً تبدیل ہوں گے!"
      ,"Final Decision": "حتمی فیصلہ"
      ,"Ready to share or archive this decision? Export the full brief.": "کیا آپ یہ فیصلہ شیئر یا محفوظ کرنا چاہتے ہیں؟ مکمل رپورٹ برآمد کریں۔"
      ,"📥 Export Executive Decision Brief": "📥 فیصلہ رپورٹ برآمد کریں"
      ,"What decision are you trying to make?": "آپ کون سا فیصلہ کرنا چاہتے ہیں؟"
      ,"Budget or Primary Constraint": "بجٹ یا بنیادی حد"
      ,"Customer Message / Claim": "صارف کا پیغام / دعویٰ"
      ,"Waiting Time (Hours)": "انتظار کا وقت (گھنٹے)"
      ,"Customer Conversation Transcript": "صارف کی گفتگو کی تفصیل"
      ,"Send": "بھیجیں"
      ,"Change language": "زبان تبدیل کریں"
      ,"Auto-detect": "خودکار شناخت"
      ,"Best Laptop Under ₹55,000 for Coding, Battery Life & Entertainment": "کوڈنگ، بیٹری اور تفریح کے لیے ₹55,000 تک بہترین لیپ ٹاپ"
      ,"A software engineering student / developer needs a reliable machine under ₹55,000 for multi-tab coding (VS Code, Docker, Node.js), long battery endurance on campus, and a vibrant display for entertainment and media streaming.": "سافٹ ویئر کے طالب علم یا ڈویلپر کو ₹55,000 سے کم میں ایسا قابلِ اعتماد لیپ ٹاپ چاہیے جو کوڈنگ، طویل بیٹری اور تفریح کے لیے اچھا ڈسپلے دے۔"
      ,"Comparing leading options for computer science students and developers balancing multi-tab compilation, campus battery endurance, and entertainment.": "کمپیوٹر کے طلبہ اور ڈویلپرز کے لیے کوڈنگ، طویل بیٹری اور تفریح کے درمیان توازن رکھنے والے نمایاں اختیارات کا موازنہ۔"
      ,"5 AI Agents Active": "۵ اے آئی ایجنٹس فعال"
      ,"Specialized Rankings": "خصوصی درجہ بندی"
      ,"Heated Rebuttals & Clashes": "گرم جوابی دلائل اور مباحثے"
      ,"Live Interactive Tuner": "براہِ راست انٹرایکٹو اسکور"
      ,"Agent's Top 3 Rankings": "ایجنٹ کے بہترین ۳ انتخاب"
      ,"Champion:": "بہترین انتخاب:"
      ,"Weighted Score": "وزنی اسکور"
      ,"Cost": "لاگت"
      ,"Power": "طاقت"
      ,"Build": "بناوٹ"
      ,"Safety": "حفاظت"
      ,"Price": "قیمت"
      ,"Rank / Score": "درجہ / اسکور"
      ,"Durability": "پائیداری"
      ,"Ergonomics": "استعمال میں آسانی"
      ,"Risk": "خطرہ"
      ,"Reset": "ری سیٹ"
    },
    gu: {
      "AI DECISION BATTLE": "એઆઈ નિર્ણય મુકાબલો",
      "Multi-Agent Support Arena": "મલ્ટિ-એજન્ટ સહાય મંચ",
      "Support Chat": "સહાય ચેટ",
      "Document Analyser": "દસ્તાવેજ વિશ્લેષક",
      "Support Tickets": "સહાય ટિકિટ",
      "Guide": "માર્ગદર્શિકા",
      "New Battle": "નવો મુકાબલો",
      "Export": "નિકાસ",
      "Website language": "વેબસાઇટની ભાષા",
      "THE AI COMBATANTS": "એઆઈ સ્પર્ધકો",
      "Agent Stand & Pitches": "એજન્ટના મંતવ્યો",
      "Specialized Rankings": "વિશેષ ક્રમ",
      "Cross-Fire Debate": "સામસામે ચર્ચા",
      "Multi-Criteria Scoreboard": "બહુ-માપદંડ સ્કોરબોર્ડ",
      "Grand Arbiter Verdict": "મુખ્ય નિર્ણાયકનો ચુકાદો",
      "Synthesis & Winner": "સારાંશ અને વિજેતા",
      "Round 1": "રાઉન્ડ ૧",
      "Round 2": "રાઉન્ડ ૨",
      "Round 3": "રાઉન્ડ ૩",
      "Round 4": "રાઉન્ડ ૪",
      "Decision Arena": "નિર્ણય મંચ",
      "Access Portal": "પ્રવેશ પોર્ટલ",
      "Online": "ઓનલાઇન",
      "Stop Guessing.": "અટકળો કરવાનું બંધ કરો.",
      "Let 5 AI Agents Battle It Out.": "૫ એઆઈ એજન્ટને સરખામણી કરવા દો.",
      "MULTI-AGENT DECISION ENGINE": "મલ્ટિ-એજન્ટ નિર્ણય પ્રણાલી",
      "🥊 Cross-Fire Debates": "🥊 સામસામે ચર્ચા",
      "⚖️ Live AHP Sliders": "⚖️ લાઇવ AHP સ્લાઇડર",
      "🏆 Arbiter Synthesis": "🏆 નિર્ણાયકનો સારાંશ",
      "POWERED BY MULTI-CRITERIA DECISION ANALYSIS (MCDA)": "બહુ-માપદંડ નિર્ણય વિશ્લેષણ (MCDA) દ્વારા સંચાલિત",
      "LOCAL PRIVATE ACCESS": "સ્થાનિક ખાનગી પ્રવેશ",
      "Sign In": "સાઇન ઇન",
      "Create Account": "ખાતું બનાવો",
      "Reset Password": "પાસવર્ડ રીસેટ કરો",
      "Username": "વપરાશકર્તા નામ",
      "e.g. naveen": "દા.ત. naveen",
      "Password": "પાસવર્ડ",
      "Your password": "તમારો પાસવર્ડ",
      "Show password": "પાસવર્ડ બતાવો",
      "Sign in to Battle Arena": "નિર્ણય મંચમાં સાઇન ઇન કરો",
      "CURRENT ACTIVE SESSION": "વર્તમાન સક્રિય સત્ર",
      "Enter Decision Arena": "નિર્ણય મંચમાં પ્રવેશો",
      "Sign Out / Switch User": "સાઇન આઉટ / વપરાશકર્તા બદલો",
      "ARENA GATEWAY": "મંચનું પ્રવેશદ્વાર",
      "Launch directly as guest or sign in with your local account.": "મહેમાન તરીકે સીધા પ્રવેશો અથવા તમારા ખાતામાં સાઇન ઇન કરો.",
      "Instant Demo Access (Guest Pass)": "તાત્કાલિક ડેમો પ્રવેશ (મહેમાન)",
      "No registration needed · 1-click launch": "નોંધણી જરૂરી નથી · એક ક્લિકમાં પ્રવેશ",
      "Quick fill:": "ઝડપથી ભરો:",
      "OR ACCOUNT ACCESS": "અથવા ખાતા દ્વારા પ્રવેશો",
      "Need help? Pre-configured account: username": "મદદ જોઈએ? પહેલેથી તૈયાર ખાતું: વપરાશકર્તા નામ",
      "Session Protected": "સત્ર સુરક્ષિત",
      "Cancel": "રદ કરો",
      "Close modal": "વિન્ડો બંધ કરો",
      "AI Decision Battle · Multi-Agent Decision Platform": "એઆઈ નિર્ણય મુકાબલો · મલ્ટિ-એજન્ટ નિર્ણય મંચ",
      "Enter AI Decision Battle Arena · Authentication": "એઆઈ નિર્ણય મંચમાં પ્રવેશ · લૉગિન"
      ,"Tech & Gadgets": "ટેકનોલોજી અને ગેજેટ્સ"
      ,"Budget: ₹55,000": "બજેટ: ₹55,000"
      ,"Contenders": "વિકલ્પો"
      ,"AI Agents": "એઆઈ એજન્ટ"
      ,"Battle Rounds": "મુકાબલાના તબક્કા"
      ,"Each agent evaluates candidates through their unique philosophy and specialized weighting.": "દરેક એજન્ટ પોતાના દૃષ્ટિકોણ અને પ્રાથમિકતાઓથી વિકલ્પોનું મૂલ્યાંકન કરે છે."
      ,"✨ Click any agent to view their pick": "✨ પસંદગી જોવા કોઈપણ એજન્ટ પર ક્લિક કરો"
      ,"Every AI agent examines the options based on their specialized priorities and crowns their individual champion.": "દરેક એઆઈ એજન્ટ પોતાની પ્રાથમિકતાઓ મુજબ વિકલ્પો તપાસીને શ્રેષ્ઠ પસંદગી કરે છે."
      ,"Stage 1 of 4": "તબક્કો 1 / 4"
      ,"Stage 2 of 4": "તબક્કો 2 / 4"
      ,"Stage 3 of 4": "તબક્કો 3 / 4"
      ,"Stage 4 of 4": "તબક્કો 4 / 4"
      ,"Round 1: Initial Stances & Champion Pitches": "તબક્કો 1: શરૂઆતના મંતવ્યો અને શ્રેષ્ઠ પસંદગી"
      ,"Round 2: Cross-Fire Debate & Counter-Attacks": "તબક્કો 2: સામસામે ચર્ચા અને જવાબી દલીલો"
      ,"Round 3: Multi-Criteria Decision Scoreboard": "તબક્કો 3: બહુ-માપદંડ નિર્ણય સ્કોરબોર્ડ"
      ,"Round 4: Grand Arbiter Consensus & Verdict": "તબક્કો 4: મુખ્ય નિર્ણાયકનો ચુકાદો"
      ,"Drag the priority sliders or select a profile below. Scores and rankings re-calculate in real time!": "પ્રાથમિકતા સ્લાઇડર બદલો અથવા પ્રોફાઇલ પસંદ કરો. સ્કોર અને ક્રમ તરત બદલાશે!"
      ,"Final Decision": "અંતિમ નિર્ણય"
      ,"Ready to share or archive this decision? Export the full brief.": "આ નિર્ણય શેર કરવો કે સાચવવો છે? સંપૂર્ણ અહેવાલ નિકાસ કરો."
      ,"📥 Export Executive Decision Brief": "📥 નિર્ણય અહેવાલ નિકાસ કરો"
      ,"What decision are you trying to make?": "તમારે કયો નિર્ણય લેવો છે?"
      ,"Budget or Primary Constraint": "બજેટ અથવા મુખ્ય મર્યાદા"
      ,"Customer Message / Claim": "ગ્રાહકનો સંદેશ / દાવો"
      ,"Waiting Time (Hours)": "રાહ જોવાનો સમય (કલાક)"
      ,"Customer Conversation Transcript": "ગ્રાહકની વાતચીતની વિગતો"
      ,"Send": "મોકલો"
      ,"Change language": "ભાષા બદલો"
      ,"Auto-detect": "આપમેળે ઓળખો"
      ,"Best Laptop Under ₹55,000 for Coding, Battery Life & Entertainment": "કોડિંગ, બેટરી અને મનોરંજન માટે ₹55,000 સુધીનો શ્રેષ્ઠ લેપટોપ"
      ,"A software engineering student / developer needs a reliable machine under ₹55,000 for multi-tab coding (VS Code, Docker, Node.js), long battery endurance on campus, and a vibrant display for entertainment and media streaming.": "સોફ્ટવેરના વિદ્યાર્થી અથવા ડેવલપરને ₹55,000થી ઓછામાં કોડિંગ, લાંબી બેટરી અને મનોરંજન માટે સારી સ્ક્રીન ધરાવતો વિશ્વસનીય લેપટોપ જોઈએ."
      ,"Comparing leading options for computer science students and developers balancing multi-tab compilation, campus battery endurance, and entertainment.": "કમ્પ્યુટર વિજ્ઞાનના વિદ્યાર્થીઓ અને ડેવલપર્સ માટે કોડિંગ, લાંબી બેટરી અને મનોરંજન વચ્ચે સંતુલન ધરાવતા વિકલ્પોની સરખામણી."
      ,"5 AI Agents Active": "5 એઆઈ એજન્ટ સક્રિય"
      ,"Specialized Rankings": "વિશેષ ક્રમ"
      ,"Heated Rebuttals & Clashes": "તીવ્ર જવાબી દલીલો અને ચર્ચા"
      ,"Live Interactive Tuner": "લાઇવ ઇન્ટરેક્ટિવ સ્કોર"
      ,"Agent's Top 3 Rankings": "એજન્ટના ટોચના 3 વિકલ્પો"
      ,"Champion:": "શ્રેષ્ઠ પસંદગી:"
      ,"Weighted Score": "ભારિત સ્કોર"
      ,"Cost": "ખર્ચ"
      ,"Power": "શક્તિ"
      ,"Build": "બનાવટ"
      ,"Safety": "સલામતી"
      ,"Price": "કિંમત"
      ,"Rank / Score": "ક્રમ / સ્કોર"
      ,"Durability": "ટકાઉપણું"
      ,"Ergonomics": "વાપરવાની અનુકૂળતા"
      ,"Risk": "જોખમ"
      ,"Reset": "રીસેટ"
    },
    kn: {
      "AI DECISION BATTLE": "ಎಐ ನಿರ್ಧಾರ ಸ್ಪರ್ಧೆ",
      "Multi-Agent Support Arena": "ಬಹು-ಏಜೆಂಟ್ ಸಹಾಯ ವೇದಿಕೆ",
      "Support Chat": "ಸಹಾಯ ಚಾಟ್",
      "Document Analyser": "ದಾಖಲೆ ವಿಶ್ಲೇಷಕ",
      "Support Tickets": "ಸಹಾಯ ಟಿಕೆಟ್‌ಗಳು",
      "Guide": "ಮಾರ್ಗದರ್ಶಿ",
      "New Battle": "ಹೊಸ ಸ್ಪರ್ಧೆ",
      "Export": "ರಫ್ತು",
      "Website language": "ವೆಬ್‌ಸೈಟ್ ಭಾಷೆ",
      "THE AI COMBATANTS": "ಎಐ ಸ್ಪರ್ಧಿಗಳು",
      "Agent Stand & Pitches": "ಏಜೆಂಟ್‌ಗಳ ಅಭಿಪ್ರಾಯಗಳು",
      "Specialized Rankings": "ವಿಶೇಷ ಶ್ರೇಯಾಂಕಗಳು",
      "Cross-Fire Debate": "ಪರಸ್ಪರ ಚರ್ಚೆ",
      "Multi-Criteria Scoreboard": "ಬಹು-ಮಾನದಂಡ ಅಂಕಪಟ್ಟಿ",
      "Grand Arbiter Verdict": "ಮುಖ್ಯ ನಿರ್ಣಾಯಕರ ತೀರ್ಪು",
      "Synthesis & Winner": "ಸಾರಾಂಶ ಮತ್ತು ವಿಜೇತ",
      "Round 1": "ಸುತ್ತು 1",
      "Round 2": "ಸುತ್ತು 2",
      "Round 3": "ಸುತ್ತು 3",
      "Round 4": "ಸುತ್ತು 4",
      "Decision Arena": "ನಿರ್ಧಾರ ವೇದಿಕೆ",
      "Access Portal": "ಪ್ರವೇಶ ದ್ವಾರ",
      "Online": "ಆನ್‌ಲೈನ್",
      "Stop Guessing.": "ಊಹಿಸುವುದನ್ನು ನಿಲ್ಲಿಸಿ.",
      "Let 5 AI Agents Battle It Out.": "5 ಎಐ ಏಜೆಂಟ್‌ಗಳನ್ನು ಹೋಲಿಸಿ.",
      "MULTI-AGENT DECISION ENGINE": "ಬಹು-ಏಜೆಂಟ್ ನಿರ್ಧಾರ ವ್ಯವಸ್ಥೆ",
      "🥊 Cross-Fire Debates": "🥊 ಪರಸ್ಪರ ಚರ್ಚೆಗಳು",
      "⚖️ Live AHP Sliders": "⚖️ ಲೈವ್ AHP ಸ್ಲೈಡರ್‌ಗಳು",
      "🏆 Arbiter Synthesis": "🏆 ನಿರ್ಣಾಯಕರ ಸಾರಾಂಶ",
      "POWERED BY MULTI-CRITERIA DECISION ANALYSIS (MCDA)": "ಬಹು-ಮಾನದಂಡ ನಿರ್ಧಾರ ವಿಶ್ಲೇಷಣೆ (MCDA) ಆಧಾರಿತ",
      "LOCAL PRIVATE ACCESS": "ಸ್ಥಳೀಯ ಖಾಸಗಿ ಪ್ರವೇಶ",
      "Sign In": "ಸೈನ್ ಇನ್",
      "Create Account": "ಖಾತೆ ರಚಿಸಿ",
      "Reset Password": "ಪಾಸ್‌ವರ್ಡ್ ಮರುಹೊಂದಿಸಿ",
      "Username": "ಬಳಕೆದಾರ ಹೆಸರು",
      "e.g. naveen": "ಉದಾ. naveen",
      "Password": "ಪಾಸ್‌ವರ್ಡ್",
      "Your password": "ನಿಮ್ಮ ಪಾಸ್‌ವರ್ಡ್",
      "Show password": "ಪಾಸ್‌ವರ್ಡ್ ತೋರಿಸಿ",
      "Sign in to Battle Arena": "ನಿರ್ಧಾರ ವೇದಿಕೆಗೆ ಸೈನ್ ಇನ್ ಮಾಡಿ",
      "CURRENT ACTIVE SESSION": "ಪ್ರಸ್ತುತ ಸಕ್ರಿಯ ಸೆಷನ್",
      "Enter Decision Arena": "ನಿರ್ಧಾರ ವೇದಿಕೆಗೆ ಪ್ರವೇಶಿಸಿ",
      "Sign Out / Switch User": "ಸೈನ್ ಔಟ್ / ಬಳಕೆದಾರರನ್ನು ಬದಲಿಸಿ",
      "ARENA GATEWAY": "ವೇದಿಕೆಯ ಪ್ರವೇಶ ದ್ವಾರ",
      "Launch directly as guest or sign in with your local account.": "ಅತಿಥಿಯಾಗಿ ನೇರವಾಗಿ ಪ್ರವೇಶಿಸಿ ಅಥವಾ ನಿಮ್ಮ ಖಾತೆಯಿಂದ ಸೈನ್ ಇನ್ ಮಾಡಿ.",
      "Instant Demo Access (Guest Pass)": "ತಕ್ಷಣದ ಡೆಮೊ ಪ್ರವೇಶ (ಅತಿಥಿ)",
      "No registration needed · 1-click launch": "ನೋಂದಣಿ ಅಗತ್ಯವಿಲ್ಲ · ಒಂದೇ ಕ್ಲಿಕ್‌ನಲ್ಲಿ ಪ್ರವೇಶ",
      "Quick fill:": "ತ್ವರಿತವಾಗಿ ತುಂಬಿ:",
      "OR ACCOUNT ACCESS": "ಅಥವಾ ಖಾತೆಯಿಂದ ಪ್ರವೇಶಿಸಿ",
      "Need help? Pre-configured account: username": "ಸಹಾಯ ಬೇಕೆ? ಮೊದಲೇ ಸಿದ್ಧಪಡಿಸಿದ ಖಾತೆ: ಬಳಕೆದಾರ ಹೆಸರು",
      "Session Protected": "ಸೆಷನ್ ಸುರಕ್ಷಿತ",
      "Cancel": "ರದ್ದುಮಾಡಿ",
      "Close modal": "ವಿಂಡೋ ಮುಚ್ಚಿ",
      "AI Decision Battle · Multi-Agent Decision Platform": "ಎಐ ನಿರ್ಧಾರ ಸ್ಪರ್ಧೆ · ಬಹು-ಏಜೆಂಟ್ ನಿರ್ಧಾರ ವೇದಿಕೆ",
      "Enter AI Decision Battle Arena · Authentication": "ಎಐ ನಿರ್ಧಾರ ವೇದಿಕೆಗೆ ಪ್ರವೇಶಿಸಿ · ಲಾಗಿನ್"
      ,"Tech & Gadgets": "ತಂತ್ರಜ್ಞಾನ ಮತ್ತು ಗ್ಯಾಜೆಟ್‌ಗಳು"
      ,"Budget: ₹55,000": "ಬಜೆಟ್: ₹55,000"
      ,"Contenders": "ಆಯ್ಕೆಗಳು"
      ,"AI Agents": "ಎಐ ಏಜೆಂಟ್‌ಗಳು"
      ,"Battle Rounds": "ಸ್ಪರ್ಧೆಯ ಹಂತಗಳು"
      ,"Each agent evaluates candidates through their unique philosophy and specialized weighting.": "ಪ್ರತಿಯೊಂದು ಏಜೆಂಟ್ ತನ್ನದೇ ಆದ ದೃಷ್ಟಿಕೋನ ಮತ್ತು ಆದ್ಯತೆಗಳೊಂದಿಗೆ ಆಯ್ಕೆಗಳನ್ನು ಮೌಲ್ಯಮಾಪನ ಮಾಡುತ್ತದೆ."
      ,"✨ Click any agent to view their pick": "✨ ಆಯ್ಕೆಯನ್ನು ನೋಡಲು ಏಜೆಂಟ್ ಮೇಲೆ ಕ್ಲಿಕ್ ಮಾಡಿ"
      ,"Every AI agent examines the options based on their specialized priorities and crowns their individual champion.": "ಪ್ರತಿಯೊಂದು ಎಐ ಏಜೆಂಟ್ ತನ್ನ ಆದ್ಯತೆಗಳ ಆಧಾರದ ಮೇಲೆ ಆಯ್ಕೆಗಳನ್ನು ಪರಿಶೀಲಿಸಿ ಅತ್ಯುತ್ತಮ ಆಯ್ಕೆಯನ್ನು ನಿರ್ಧರಿಸುತ್ತದೆ."
      ,"Stage 1 of 4": "ಹಂತ 1 / 4"
      ,"Stage 2 of 4": "ಹಂತ 2 / 4"
      ,"Stage 3 of 4": "ಹಂತ 3 / 4"
      ,"Stage 4 of 4": "ಹಂತ 4 / 4"
      ,"Round 1: Initial Stances & Champion Pitches": "ಹಂತ 1: ಆರಂಭಿಕ ಅಭಿಪ್ರಾಯಗಳು ಮತ್ತು ಅತ್ಯುತ್ತಮ ಆಯ್ಕೆ"
      ,"Round 2: Cross-Fire Debate & Counter-Attacks": "ಹಂತ 2: ಪರಸ್ಪರ ಚರ್ಚೆ ಮತ್ತು ಪ್ರತಿವಾದಗಳು"
      ,"Round 3: Multi-Criteria Decision Scoreboard": "ಹಂತ 3: ಬಹು-ಮಾನದಂಡ ನಿರ್ಧಾರ ಅಂಕಪಟ್ಟಿ"
      ,"Round 4: Grand Arbiter Consensus & Verdict": "ಹಂತ 4: ಮುಖ್ಯ ನಿರ್ಣಾಯಕರ ತೀರ್ಪು"
      ,"Drag the priority sliders or select a profile below. Scores and rankings re-calculate in real time!": "ಆದ್ಯತೆಯ ಸ್ಲೈಡರ್ ಬದಲಿಸಿ ಅಥವಾ ಪ್ರೊಫೈಲ್ ಆಯ್ಕೆಮಾಡಿ. ಅಂಕಗಳು ತಕ್ಷಣ ಬದಲಾಗುತ್ತವೆ!"
      ,"Final Decision": "ಅಂತಿಮ ನಿರ್ಧಾರ"
      ,"Ready to share or archive this decision? Export the full brief.": "ಈ ನಿರ್ಧಾರವನ್ನು ಹಂಚಿಕೊಳ್ಳಲು ಅಥವಾ ಉಳಿಸಲು ಬಯಸುವಿರಾ? ಪೂರ್ಣ ವರದಿಯನ್ನು ರಫ್ತು ಮಾಡಿ."
      ,"📥 Export Executive Decision Brief": "📥 ನಿರ್ಧಾರ ವರದಿಯನ್ನು ರಫ್ತು ಮಾಡಿ"
      ,"What decision are you trying to make?": "ನೀವು ಯಾವ ನಿರ್ಧಾರ ತೆಗೆದುಕೊಳ್ಳಲು ಬಯಸುತ್ತೀರಿ?"
      ,"Budget or Primary Constraint": "ಬಜೆಟ್ ಅಥವಾ ಮುಖ್ಯ ಮಿತಿ"
      ,"Customer Message / Claim": "ಗ್ರಾಹಕರ ಸಂದೇಶ / ದಾವೆ"
      ,"Waiting Time (Hours)": "ಕಾಯುವ ಸಮಯ (ಗಂಟೆಗಳು)"
      ,"Customer Conversation Transcript": "ಗ್ರಾಹಕರ ಸಂಭಾಷಣೆಯ ವಿವರ"
      ,"Send": "ಕಳುಹಿಸಿ"
      ,"Change language": "ಭಾಷೆ ಬದಲಿಸಿ"
      ,"Auto-detect": "ಸ್ವಯಂ ಪತ್ತೆ"
      ,"Best Laptop Under ₹55,000 for Coding, Battery Life & Entertainment": "ಕೋಡಿಂಗ್, ಬ್ಯಾಟರಿ ಮತ್ತು ಮನರಂಜನೆಗಾಗಿ ₹55,000 ಒಳಗಿನ ಅತ್ಯುತ್ತಮ ಲ್ಯಾಪ್‌ಟಾಪ್"
      ,"A software engineering student / developer needs a reliable machine under ₹55,000 for multi-tab coding (VS Code, Docker, Node.js), long battery endurance on campus, and a vibrant display for entertainment and media streaming.": "ಸಾಫ್ಟ್‌ವೇರ್ ವಿದ್ಯಾರ್ಥಿ ಅಥವಾ ಡೆವಲಪರ್‌ಗೆ ಕೋಡಿಂಗ್, ದೀರ್ಘ ಬ್ಯಾಟರಿ ಮತ್ತು ಮನರಂಜನೆಗೆ ಉತ್ತಮ ಪರದೆಯಿರುವ ₹55,000 ಒಳಗಿನ ವಿಶ್ವಾಸಾರ್ಹ ಲ್ಯಾಪ್‌ಟಾಪ್ ಬೇಕು."
      ,"Comparing leading options for computer science students and developers balancing multi-tab compilation, campus battery endurance, and entertainment.": "ಕೋಡಿಂಗ್, ದೀರ್ಘ ಬ್ಯಾಟರಿ ಮತ್ತು ಮನರಂಜನೆಗೆ ಹೊಂದುವ ಪ್ರಮುಖ ಆಯ್ಕೆಗಳ ಹೋಲಿಕೆ."
      ,"5 AI Agents Active": "5 ಎಐ ಏಜೆಂಟ್‌ಗಳು ಸಕ್ರಿಯ"
      ,"Specialized Rankings": "ವಿಶೇಷ ಶ್ರೇಯಾಂಕಗಳು"
      ,"Heated Rebuttals & Clashes": "ತೀವ್ರ ಪ್ರತಿವಾದಗಳು ಮತ್ತು ಚರ್ಚೆಗಳು"
      ,"Live Interactive Tuner": "ಲೈವ್ ಸಂವಾದಾತ್ಮಕ ಅಂಕಪಟ್ಟಿ"
      ,"Agent's Top 3 Rankings": "ಏಜೆಂಟ್‌ನ ಪ್ರಮುಖ 3 ಆಯ್ಕೆಗಳು"
      ,"Champion:": "ಅತ್ಯುತ್ತಮ ಆಯ್ಕೆ:"
      ,"Weighted Score": "ತೂಕದ ಅಂಕ"
      ,"Cost": "ವೆಚ್ಚ"
      ,"Power": "ಶಕ್ತಿ"
      ,"Build": "ನಿರ್ಮಾಣ"
      ,"Safety": "ಸುರಕ್ಷತೆ"
      ,"Price": "ಬೆಲೆ"
      ,"Rank / Score": "ಶ್ರೇಣಿ / ಅಂಕ"
      ,"Durability": "ಬಾಳಿಕೆ"
      ,"Ergonomics": "ಬಳಕೆಯ ಅನುಕೂಲ"
      ,"Risk": "ಅಪಾಯ"
      ,"Reset": "ಮರುಹೊಂದಿಸಿ"
    },
    or: {
      "AI DECISION BATTLE": "ଏଆଇ ନିଷ୍ପତ୍ତି ପ୍ରତିଯୋଗିତା",
      "Multi-Agent Support Arena": "ବହୁ-ଏଜେଣ୍ଟ ସହାୟତା ମଞ୍ଚ",
      "Support Chat": "ସହାୟତା ଚାଟ୍",
      "Document Analyser": "ଦଲିଲ ବିଶ୍ଳେଷକ",
      "Support Tickets": "ସହାୟତା ଟିକେଟ୍",
      "Guide": "ମାର୍ଗଦର୍ଶିକା",
      "New Battle": "ନୂଆ ପ୍ରତିଯୋଗିତା",
      "Export": "ରପ୍ତାନି",
      "Website language": "ୱେବସାଇଟ୍ ଭାଷା",
      "THE AI COMBATANTS": "ଏଆଇ ପ୍ରତିଯୋଗୀ",
      "Agent Stand & Pitches": "ଏଜେଣ୍ଟଙ୍କ ମତାମତ",
      "Specialized Rankings": "ବିଶେଷ ମାନ୍ୟତା",
      "Cross-Fire Debate": "ପରସ୍ପର ଆଲୋଚନା",
      "Multi-Criteria Scoreboard": "ବହୁ-ମାନଦଣ୍ଡ ସ୍କୋରବୋର୍ଡ",
      "Grand Arbiter Verdict": "ମୁଖ୍ୟ ବିଚାରକଙ୍କ ରାୟ",
      "Synthesis & Winner": "ସାରାଂଶ ଓ ବିଜେତା",
      "Round 1": "ପର୍ଯ୍ୟାୟ ୧",
      "Round 2": "ପର୍ଯ୍ୟାୟ ୨",
      "Round 3": "ପର୍ଯ୍ୟାୟ ୩",
      "Round 4": "ପର୍ଯ୍ୟାୟ ୪",
      "Decision Arena": "ନିଷ୍ପତ୍ତି ମଞ୍ଚ",
      "Access Portal": "ପ୍ରବେଶ ଦ୍ୱାର",
      "Online": "ଅନଲାଇନ୍",
      "Stop Guessing.": "ଅନୁମାନ କରିବା ବନ୍ଦ କରନ୍ତୁ।",
      "Let 5 AI Agents Battle It Out.": "୫ଟି ଏଆଇ ଏଜେଣ୍ଟକୁ ତୁଳନା କରନ୍ତୁ।",
      "MULTI-AGENT DECISION ENGINE": "ବହୁ-ଏଜେଣ୍ଟ ନିଷ୍ପତ୍ତି ବ୍ୟବସ୍ଥା",
      "🥊 Cross-Fire Debates": "🥊 ପରସ୍ପର ଆଲୋଚନା",
      "⚖️ Live AHP Sliders": "⚖️ ଲାଇଭ୍ AHP ସ୍ଲାଇଡର୍",
      "🏆 Arbiter Synthesis": "🏆 ବିଚାରକଙ୍କ ସାରାଂଶ",
      "POWERED BY MULTI-CRITERIA DECISION ANALYSIS (MCDA)": "ବହୁ-ମାନଦଣ୍ଡ ନିଷ୍ପତ୍ତି ବିଶ୍ଳେଷଣ (MCDA) ଦ୍ୱାରା ପରିଚାଳିତ",
      "LOCAL PRIVATE ACCESS": "ସ୍ଥାନୀୟ ବ୍ୟକ୍ତିଗତ ପ୍ରବେଶ",
      "Sign In": "ସାଇନ୍ ଇନ୍",
      "Create Account": "ଖାତା ତିଆରି କରନ୍ତୁ",
      "Reset Password": "ପାସୱାର୍ଡ ପୁନଃସେଟ୍ କରନ୍ତୁ",
      "Username": "ବ୍ୟବହାରକାରୀ ନାମ",
      "e.g. naveen": "ଉଦାହରଣ: naveen",
      "Password": "ପାସୱାର୍ଡ",
      "Your password": "ଆପଣଙ୍କ ପାସୱାର୍ଡ",
      "Show password": "ପାସୱାର୍ଡ ଦେଖାନ୍ତୁ",
      "Sign in to Battle Arena": "ନିଷ୍ପତ୍ତି ମଞ୍ଚରେ ସାଇନ୍ ଇନ୍ କରନ୍ତୁ",
      "CURRENT ACTIVE SESSION": "ବର୍ତ୍ତମାନ ସକ୍ରିୟ ସେସନ୍",
      "Enter Decision Arena": "ନିଷ୍ପତ୍ତି ମଞ୍ଚରେ ପ୍ରବେଶ କରନ୍ତୁ",
      "Sign Out / Switch User": "ସାଇନ୍ ଆଉଟ୍ / ବ୍ୟବହାରକାରୀ ବଦଳାନ୍ତୁ",
      "ARENA GATEWAY": "ମଞ୍ଚ ପ୍ରବେଶ ଦ୍ୱାର",
      "Launch directly as guest or sign in with your local account.": "ଅତିଥି ଭାବେ ସିଧା ପ୍ରବେଶ କରନ୍ତୁ କିମ୍ବା ଖାତାରେ ସାଇନ୍ ଇନ୍ କରନ୍ତୁ।",
      "Instant Demo Access (Guest Pass)": "ତୁରନ୍ତ ଡେମୋ ପ୍ରବେଶ (ଅତିଥି)",
      "No registration needed · 1-click launch": "ପଞ୍ଜୀକରଣ ଦରକାର ନାହିଁ · ଗୋଟିଏ କ୍ଲିକ୍‌ରେ ପ୍ରବେଶ",
      "Quick fill:": "ଶୀଘ୍ର ପୂରଣ:",
      "OR ACCOUNT ACCESS": "କିମ୍ବା ଖାତା ଦ୍ୱାରା ପ୍ରବେଶ",
      "Need help? Pre-configured account: username": "ସାହାଯ୍ୟ ଦରକାର? ପୂର୍ବରୁ ଥିବା ଖାତା: ବ୍ୟବହାରକାରୀ ନାମ",
      "Session Protected": "ସେସନ୍ ସୁରକ୍ଷିତ",
      "Cancel": "ବାତିଲ୍",
      "Close modal": "ୱିଣ୍ଡୋ ବନ୍ଦ କରନ୍ତୁ",
      "AI Decision Battle · Multi-Agent Decision Platform": "ଏଆଇ ନିଷ୍ପତ୍ତି ପ୍ରତିଯୋଗିତା · ବହୁ-ଏଜେଣ୍ଟ ନିଷ୍ପତ୍ତି ମଞ୍ଚ",
      "Enter AI Decision Battle Arena · Authentication": "ଏଆଇ ନିଷ୍ପତ୍ତି ମଞ୍ଚରେ ପ୍ରବେଶ · ଲଗଇନ୍"
      ,"Tech & Gadgets": "ପ୍ରଯୁକ୍ତିବିଦ୍ୟା ଓ ଗ୍ୟାଜେଟ୍"
      ,"Budget: ₹55,000": "ବଜେଟ୍: ₹55,000"
      ,"Contenders": "ବିକଳ୍ପ"
      ,"AI Agents": "ଏଆଇ ଏଜେଣ୍ଟ"
      ,"Battle Rounds": "ପ୍ରତିଯୋଗିତା ପର୍ଯ୍ୟାୟ"
      ,"Each agent evaluates candidates through their unique philosophy and specialized weighting.": "ପ୍ରତ୍ୟେକ ଏଜେଣ୍ଟ ନିଜସ୍ୱ ଦୃଷ୍ଟିକୋଣ ଓ ପ୍ରାଥମିକତା ଅନୁସାରେ ବିକଳ୍ପଗୁଡ଼ିକର ମୂଲ୍ୟାଙ୍କନ କରେ।"
      ,"✨ Click any agent to view their pick": "✨ ପସନ୍ଦ ଦେଖିବାକୁ ଯେକୌଣସି ଏଜେଣ୍ଟକୁ କ୍ଲିକ୍ କରନ୍ତୁ"
      ,"Every AI agent examines the options based on their specialized priorities and crowns their individual champion.": "ପ୍ରତ୍ୟେକ ଏଆଇ ଏଜେଣ୍ଟ ନିଜ ପ୍ରାଥମିକତା ଅନୁସାରେ ବିକଳ୍ପ ଯାଞ୍ଚ କରି ଶ୍ରେଷ୍ଠଟି ବାଛେ।"
      ,"Stage 1 of 4": "ପର୍ଯ୍ୟାୟ ୧ / ୪"
      ,"Stage 2 of 4": "ପର୍ଯ୍ୟାୟ ୨ / ୪"
      ,"Stage 3 of 4": "ପର୍ଯ୍ୟାୟ ୩ / ୪"
      ,"Stage 4 of 4": "ପର୍ଯ୍ୟାୟ ୪ / ୪"
      ,"Round 1: Initial Stances & Champion Pitches": "ପର୍ଯ୍ୟାୟ ୧: ପ୍ରାରମ୍ଭିକ ମତ ଓ ଶ୍ରେଷ୍ଠ ପସନ୍ଦ"
      ,"Round 2: Cross-Fire Debate & Counter-Attacks": "ପର୍ଯ୍ୟାୟ ୨: ପରସ୍ପର ଆଲୋଚନା ଓ ଜବାବ"
      ,"Round 3: Multi-Criteria Decision Scoreboard": "ପର୍ଯ୍ୟାୟ ୩: ବହୁ-ମାନଦଣ୍ଡ ନିଷ୍ପତ୍ତି ସ୍କୋରବୋର୍ଡ"
      ,"Round 4: Grand Arbiter Consensus & Verdict": "ପର୍ଯ୍ୟାୟ ୪: ମୁଖ୍ୟ ବିଚାରକଙ୍କ ନିଷ୍ପତ୍ତି"
      ,"Drag the priority sliders or select a profile below. Scores and rankings re-calculate in real time!": "ପ୍ରାଥମିକତା ସ୍ଲାଇଡର୍ ବଦଳାନ୍ତୁ କିମ୍ବା ପ୍ରୋଫାଇଲ୍ ବାଛନ୍ତୁ। ସ୍କୋର ତୁରନ୍ତ ବଦଳିବ!"
      ,"Final Decision": "ଅନ୍ତିମ ନିଷ୍ପତ୍ତି"
      ,"Ready to share or archive this decision? Export the full brief.": "ଏହି ନିଷ୍ପତ୍ତି ସେୟାର୍ କିମ୍ବା ସଂରକ୍ଷଣ କରିବେ? ସମ୍ପୂର୍ଣ୍ଣ ରିପୋର୍ଟ ରପ୍ତାନି କରନ୍ତୁ।"
      ,"📥 Export Executive Decision Brief": "📥 ନିଷ୍ପତ୍ତି ରିପୋର୍ଟ ରପ୍ତାନି କରନ୍ତୁ"
      ,"What decision are you trying to make?": "ଆପଣ କେଉଁ ନିଷ୍ପତ୍ତି ନେବାକୁ ଚାହୁଁଛନ୍ତି?"
      ,"Budget or Primary Constraint": "ବଜେଟ୍ କିମ୍ବା ମୁଖ୍ୟ ସୀମା"
      ,"Customer Message / Claim": "ଗ୍ରାହକଙ୍କ ବାର୍ତ୍ତା / ଦାବି"
      ,"Waiting Time (Hours)": "ଅପେକ୍ଷା ସମୟ (ଘଣ୍ଟା)"
      ,"Customer Conversation Transcript": "ଗ୍ରାହକଙ୍କ କଥାବାର୍ତ୍ତା ବିବରଣୀ"
      ,"Send": "ପଠାନ୍ତୁ"
      ,"Change language": "ଭାଷା ବଦଳାନ୍ତୁ"
      ,"Auto-detect": "ସ୍ୱୟଂଚାଳିତ ଚିହ୍ନଟ"
      ,"Best Laptop Under ₹55,000 for Coding, Battery Life & Entertainment": "କୋଡିଂ, ବ୍ୟାଟେରୀ ଓ ମନୋରଞ୍ଜନ ପାଇଁ ₹55,000 ମଧ୍ୟରେ ସର୍ବୋତ୍ତମ ଲାପଟପ୍"
      ,"A software engineering student / developer needs a reliable machine under ₹55,000 for multi-tab coding (VS Code, Docker, Node.js), long battery endurance on campus, and a vibrant display for entertainment and media streaming.": "ସଫ୍ଟୱେର୍ ଛାତ୍ର କିମ୍ବା ଡେଭଲପରଙ୍କୁ କୋଡିଂ, ଦୀର୍ଘ ବ୍ୟାଟେରୀ ଓ ମନୋରଞ୍ଜନ ପାଇଁ ଭଲ ଡିସ୍ପ୍ଲେ ସହ ₹55,000 ମଧ୍ୟରେ ଏକ ଭରସାଯୋଗ୍ୟ ଲାପଟପ୍ ଦରକାର।"
      ,"Comparing leading options for computer science students and developers balancing multi-tab compilation, campus battery endurance, and entertainment.": "କୋଡିଂ, ଦୀର୍ଘ ବ୍ୟାଟେରୀ ଓ ମନୋରଞ୍ଜନ ପାଇଁ ଉପଯୁକ୍ତ ମୁଖ୍ୟ ବିକଳ୍ପଗୁଡ଼ିକର ତୁଳନା।"
      ,"5 AI Agents Active": "୫ଟି ଏଆଇ ଏଜେଣ୍ଟ ସକ୍ରିୟ"
      ,"Specialized Rankings": "ବିଶେଷ ମାନ୍ୟତା"
      ,"Heated Rebuttals & Clashes": "ତୀବ୍ର ଜବାବ ଓ ଆଲୋଚନା"
      ,"Live Interactive Tuner": "ଲାଇଭ୍ ଇଣ୍ଟରାକ୍ଟିଭ୍ ସ୍କୋର"
      ,"Agent's Top 3 Rankings": "ଏଜେଣ୍ଟଙ୍କ ଶ୍ରେଷ୍ଠ ୩ଟି ପସନ୍ଦ"
      ,"Champion:": "ଶ୍ରେଷ୍ଠ ପସନ୍ଦ:"
      ,"Weighted Score": "ଭାରିତ ସ୍କୋର"
      ,"Cost": "ଖର୍ଚ୍ଚ"
      ,"Power": "କ୍ଷମତା"
      ,"Build": "ଗଠନ"
      ,"Safety": "ସୁରକ୍ଷା"
      ,"Price": "ମୂଲ୍ୟ"
      ,"Rank / Score": "ମାନ୍ୟତା / ସ୍କୋର"
      ,"Durability": "ସ୍ଥାୟୀତ୍ୱ"
      ,"Ergonomics": "ବ୍ୟବହାର ସୁବିଧା"
      ,"Risk": "ବିପଦ"
      ,"Reset": "ପୁନଃସେଟ୍"
    },
    ml: {
      "AI DECISION BATTLE": "എഐ തീരുമാന മത്സരം",
      "Multi-Agent Support Arena": "മൾട്ടി-ഏജന്റ് സഹായ വേദി",
      "Support Chat": "സഹായ ചാറ്റ്",
      "Document Analyser": "രേഖാ വിശകലനം",
      "Support Tickets": "സഹായ ടിക്കറ്റുകൾ",
      "Guide": "വഴികാട്ടി",
      "New Battle": "പുതിയ മത്സരം",
      "Export": "കയറ്റുമതി",
      "Website language": "വെബ്സൈറ്റ് ഭാഷ",
      "THE AI COMBATANTS": "എഐ മത്സരാർത്ഥികൾ",
      "Agent Stand & Pitches": "ഏജന്റുമാരുടെ അഭിപ്രായങ്ങൾ",
      "Specialized Rankings": "പ്രത്യേക റാങ്കിങ്ങുകൾ",
      "Cross-Fire Debate": "പരസ്പര സംവാദം",
      "Multi-Criteria Scoreboard": "ബഹുമാനദണ്ഡ സ്കോർബോർഡ്",
      "Grand Arbiter Verdict": "മുഖ്യ വിധികർത്താവിന്റെ തീരുമാനം",
      "Synthesis & Winner": "സംഗ്രഹവും വിജയിയും",
      "Round 1": "ഘട്ടം 1",
      "Round 2": "ഘട്ടം 2",
      "Round 3": "ഘട്ടം 3",
      "Round 4": "ഘട്ടം 4",
      "Decision Arena": "തീരുമാന വേദി",
      "Access Portal": "പ്രവേശന കവാടം",
      "Online": "ഓൺലൈൻ",
      "Stop Guessing.": "ഊഹിക്കുന്നത് നിർത്തൂ.",
      "Let 5 AI Agents Battle It Out.": "5 എഐ ഏജന്റുമാരെ താരതമ്യം ചെയ്യൂ.",
      "MULTI-AGENT DECISION ENGINE": "മൾട്ടി-ഏജന്റ് തീരുമാന സംവിധാനം",
      "🥊 Cross-Fire Debates": "🥊 പരസ്പര സംവാദങ്ങൾ",
      "⚖️ Live AHP Sliders": "⚖️ തത്സമയ AHP സ്ലൈഡറുകൾ",
      "🏆 Arbiter Synthesis": "🏆 വിധികർത്താവിന്റെ സംഗ്രഹം",
      "POWERED BY MULTI-CRITERIA DECISION ANALYSIS (MCDA)": "ബഹുമാനദണ്ഡ തീരുമാന വിശകലനം (MCDA) ഉപയോഗിച്ച് പ്രവർത്തിക്കുന്നു",
      "LOCAL PRIVATE ACCESS": "പ്രാദേശിക സ്വകാര്യ പ്രവേശനം",
      "Sign In": "സൈൻ ഇൻ",
      "Create Account": "അക്കൗണ്ട് സൃഷ്ടിക്കുക",
      "Reset Password": "പാസ്‌വേഡ് പുനഃസജ്ജമാക്കുക",
      "Username": "ഉപയോക്തൃനാമം",
      "e.g. naveen": "ഉദാ. naveen",
      "Password": "പാസ്‌വേഡ്",
      "Your password": "നിങ്ങളുടെ പാസ്‌വേഡ്",
      "Show password": "പാസ്‌വേഡ് കാണിക്കുക",
      "Sign in to Battle Arena": "തീരുമാന വേദിയിൽ സൈൻ ഇൻ ചെയ്യുക",
      "CURRENT ACTIVE SESSION": "നിലവിലെ സജീവ സെഷൻ",
      "Enter Decision Arena": "തീരുമാന വേദിയിലേക്ക് പ്രവേശിക്കുക",
      "Sign Out / Switch User": "സൈൻ ഔട്ട് / ഉപയോക്താവിനെ മാറ്റുക",
      "ARENA GATEWAY": "വേദിയുടെ പ്രവേശന കവാടം",
      "Launch directly as guest or sign in with your local account.": "അതിഥിയായി നേരിട്ട് പ്രവേശിക്കുക അല്ലെങ്കിൽ നിങ്ങളുടെ അക്കൗണ്ടിൽ സൈൻ ഇൻ ചെയ്യുക.",
      "Instant Demo Access (Guest Pass)": "തൽക്ഷണ ഡെമോ പ്രവേശനം (അതിഥി)",
      "No registration needed · 1-click launch": "രജിസ്ട്രേഷൻ ആവശ്യമില്ല · ഒറ്റ ക്ലിക്കിൽ പ്രവേശിക്കാം",
      "Quick fill:": "വേഗത്തിൽ പൂരിപ്പിക്കുക:",
      "OR ACCOUNT ACCESS": "അല്ലെങ്കിൽ അക്കൗണ്ട് വഴി പ്രവേശിക്കുക",
      "Need help? Pre-configured account: username": "സഹായം വേണോ? മുൻകൂട്ടി സജ്ജമാക്കിയ അക്കൗണ്ട്: ഉപയോക്തൃനാമം",
      "Session Protected": "സെഷൻ സുരക്ഷിതമാണ്",
      "Cancel": "റദ്ദാക്കുക",
      "Close modal": "ജാലകം അടയ്ക്കുക",
      "AI Decision Battle · Multi-Agent Decision Platform": "എഐ തീരുമാന മത്സരം · മൾട്ടി-ഏജന്റ് തീരുമാന വേദി",
      "Enter AI Decision Battle Arena · Authentication": "എഐ തീരുമാന വേദിയിലേക്ക് പ്രവേശിക്കുക · ലോഗിൻ"
      ,"Tech & Gadgets": "സാങ്കേതികവിദ്യയും ഗാഡ്ജറ്റുകളും"
      ,"Budget: ₹55,000": "ബജറ്റ്: ₹55,000"
      ,"Contenders": "ഓപ്ഷനുകൾ"
      ,"AI Agents": "എഐ ഏജന്റുകൾ"
      ,"Battle Rounds": "മത്സര ഘട്ടങ്ങൾ"
      ,"Each agent evaluates candidates through their unique philosophy and specialized weighting.": "ഓരോ ഏജന്റും സ്വന്തം കാഴ്ചപ്പാടും മുൻഗണനകളും ഉപയോഗിച്ച് ഓപ്ഷനുകൾ വിലയിരുത്തുന്നു."
      ,"✨ Click any agent to view their pick": "✨ തിരഞ്ഞെടുപ്പ് കാണാൻ ഏതെങ്കിലും ഏജന്റിൽ ക്ലിക്ക് ചെയ്യുക"
      ,"Every AI agent examines the options based on their specialized priorities and crowns their individual champion.": "ഓരോ എഐ ഏജന്റും സ്വന്തം മുൻഗണനകൾ അനുസരിച്ച് ഓപ്ഷനുകൾ പരിശോധിച്ച് മികച്ചത് തിരഞ്ഞെടുക്കുന്നു."
      ,"Stage 1 of 4": "ഘട്ടം 1 / 4"
      ,"Stage 2 of 4": "ഘട്ടം 2 / 4"
      ,"Stage 3 of 4": "ഘട്ടം 3 / 4"
      ,"Stage 4 of 4": "ഘട്ടം 4 / 4"
      ,"Round 1: Initial Stances & Champion Pitches": "ഘട്ടം 1: ആദ്യ അഭിപ്രായങ്ങളും മികച്ച തിരഞ്ഞെടുപ്പും"
      ,"Round 2: Cross-Fire Debate & Counter-Attacks": "ഘട്ടം 2: പരസ്പര സംവാദവും മറുപടികളും"
      ,"Round 3: Multi-Criteria Decision Scoreboard": "ഘട്ടം 3: ബഹുമാനദണ്ഡ തീരുമാന സ്കോർബോർഡ്"
      ,"Round 4: Grand Arbiter Consensus & Verdict": "ഘട്ടം 4: മുഖ്യ വിധികർത്താവിന്റെ തീരുമാനം"
      ,"Drag the priority sliders or select a profile below. Scores and rankings re-calculate in real time!": "മുൻഗണന സ്ലൈഡറുകൾ മാറ്റുക അല്ലെങ്കിൽ ഒരു പ്രൊഫൈൽ തിരഞ്ഞെടുക്കുക. സ്കോറുകൾ ഉടൻ മാറും!"
      ,"Final Decision": "അന്തിമ തീരുമാനം"
      ,"Ready to share or archive this decision? Export the full brief.": "ഈ തീരുമാനം പങ്കിടണോ സൂക്ഷിക്കണോ? പൂർണ്ണ റിപ്പോർട്ട് കയറ്റുമതി ചെയ്യുക."
      ,"📥 Export Executive Decision Brief": "📥 തീരുമാന റിപ്പോർട്ട് കയറ്റുമതി ചെയ്യുക"
      ,"What decision are you trying to make?": "നിങ്ങൾ എടുക്കാൻ ആഗ്രഹിക്കുന്ന തീരുമാനം എന്താണ്?"
      ,"Budget or Primary Constraint": "ബജറ്റ് അല്ലെങ്കിൽ പ്രധാന പരിധി"
      ,"Customer Message / Claim": "ഉപഭോക്തൃ സന്ദേശം / അവകാശവാദം"
      ,"Waiting Time (Hours)": "കാത്തിരിപ്പ് സമയം (മണിക്കൂർ)"
      ,"Customer Conversation Transcript": "ഉപഭോക്തൃ സംഭാഷണത്തിന്റെ വിശദാംശങ്ങൾ"
      ,"Send": "അയയ്ക്കുക"
      ,"Change language": "ഭാഷ മാറ്റുക"
      ,"Auto-detect": "സ്വയം കണ്ടെത്തുക"
      ,"Best Laptop Under ₹55,000 for Coding, Battery Life & Entertainment": "കോഡിംഗ്, ബാറ്ററി, വിനോദം എന്നിവയ്ക്കായി ₹55,000-ൽ താഴെയുള്ള മികച്ച ലാപ്‌ടോപ്പ്"
      ,"A software engineering student / developer needs a reliable machine under ₹55,000 for multi-tab coding (VS Code, Docker, Node.js), long battery endurance on campus, and a vibrant display for entertainment and media streaming.": "സോഫ്റ്റ്‌വെയർ വിദ്യാർത്ഥിക്കോ ഡെവലപ്പർക്കോ കോഡിംഗ്, ദീർഘ ബാറ്ററി, വിനോദത്തിനുള്ള മികച്ച സ്ക്രീൻ എന്നിവയുള്ള ₹55,000-ൽ താഴെയുള്ള വിശ്വസനീയ ലാപ്‌ടോപ്പ് ആവശ്യമാണ്."
      ,"Comparing leading options for computer science students and developers balancing multi-tab compilation, campus battery endurance, and entertainment.": "കോഡിംഗ്, ദീർഘ ബാറ്ററി, വിനോദം എന്നിവയ്ക്ക് അനുയോജ്യമായ പ്രധാന ലാപ്‌ടോപ്പ് ഓപ്ഷനുകളുടെ താരതമ്യം."
      ,"5 AI Agents Active": "5 എഐ ഏജന്റുകൾ സജീവം"
      ,"Specialized Rankings": "പ്രത്യേക റാങ്കിങ്ങുകൾ"
      ,"Heated Rebuttals & Clashes": "ശക്തമായ മറുപടികളും സംവാദങ്ങളും"
      ,"Live Interactive Tuner": "തത്സമയ ഇന്ററാക്ടീവ് സ്കോർ"
      ,"Agent's Top 3 Rankings": "ഏജന്റിന്റെ മികച്ച 3 തിരഞ്ഞെടുപ്പുകൾ"
      ,"Champion:": "മികച്ച തിരഞ്ഞെടുപ്പ്:"
      ,"Weighted Score": "ഭാരിത സ്കോർ"
      ,"Cost": "ചെലവ്"
      ,"Power": "ശക്തി"
      ,"Build": "നിർമ്മാണം"
      ,"Safety": "സുരക്ഷ"
      ,"Price": "വില"
      ,"Rank / Score": "റാങ്ക് / സ്കോർ"
      ,"Durability": "ഈടുനിൽപ്പ്"
      ,"Ergonomics": "ഉപയോഗസൗകര്യം"
      ,"Risk": "അപകടസാധ്യത"
      ,"Reset": "പുനഃസജ്ജമാക്കുക"
    }
  };

  const sourceText = new WeakMap();
  const lastTranslatedText = new WeakMap();
  const lastTranslatedLanguage = new WeakMap();
  const sourceAttributes = new WeakMap();
  const lastTranslatedAttributes = new WeakMap();
  let observer;
  let activeLanguage = "en";
  const originalTitle = document.title;

  function normalize(value) {
    return value.replace(/\s+/g, " ").trim();
  }

  function translateValue(value) {
    const source = normalize(value);
    const translated = translations[activeLanguage] && translations[activeLanguage][source];
    if (!translated) return value;
    const leading = value.match(/^\s*/)[0];
    const trailing = value.match(/\s*$/)[0];
    return `${leading}${translated}${trailing}`;
  }

  function translateTextNode(node) {
    const current = node.nodeValue || "";
    if (!current.trim()) return;
    const previousTranslation = lastTranslatedText.get(node);
    if (previousTranslation === current && lastTranslatedLanguage.get(node) === activeLanguage) return;
    const source = previousTranslation ? sourceText.get(node) : current;
    sourceText.set(node, source);
    const translated = translateValue(source);
    if (translated !== current) {
      node.nodeValue = translated;
      lastTranslatedText.set(node, translated);
      lastTranslatedLanguage.set(node, activeLanguage);
    } else {
      lastTranslatedText.delete(node);
      lastTranslatedLanguage.delete(node);
    }
  }

  function translateAttributes(element) {
    ["placeholder", "title", "aria-label"].forEach((attribute) => {
      if (!element.hasAttribute(attribute)) return;
      let originals = sourceAttributes.get(element);
      if (!originals) {
        originals = {};
        sourceAttributes.set(element, originals);
      }
      let last = lastTranslatedAttributes.get(element);
      if (!last) {
        last = {};
        lastTranslatedAttributes.set(element, last);
      }
      const current = element.getAttribute(attribute);
      const source = last[attribute] === current ? originals[attribute] : current;
      originals[attribute] = source;
      const translated = translateValue(source);
      if (translated !== current) {
        element.setAttribute(attribute, translated);
        last[attribute] = translated;
      } else {
        delete last[attribute];
      }
    });
  }

  function translateSubtree(root) {
    if (!root || activeLanguage === "en") {
      if (root && activeLanguage === "en") {
        const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
        let textNode;
        while ((textNode = walker.nextNode())) translateTextNode(textNode);
        if (root.nodeType === Node.ELEMENT_NODE) {
          translateAttributes(root);
          root.querySelectorAll("[placeholder], [title], [aria-label]").forEach(translateAttributes);
        }
      }
      return;
    }
    if (root.nodeType === Node.TEXT_NODE) {
      translateTextNode(root);
      return;
    }
    if (root.nodeType !== Node.ELEMENT_NODE && root.nodeType !== Node.DOCUMENT_FRAGMENT_NODE) return;
    if (root.nodeType === Node.ELEMENT_NODE) translateAttributes(root);
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode(node) {
        const parent = node.parentElement;
        return parent && !parent.closest("script, style, noscript")
          ? NodeFilter.FILTER_ACCEPT
          : NodeFilter.FILTER_REJECT;
      },
    });
    let node;
    while ((node = walker.nextNode())) translateTextNode(node);
    if (root.nodeType === Node.ELEMENT_NODE) {
      root.querySelectorAll("[placeholder], [title], [aria-label]").forEach(translateAttributes);
    }
  }

  function setLanguage(language) {
    activeLanguage = translations[language] ? language : "en";
    document.documentElement.lang = activeLanguage;
    document.documentElement.dir = activeLanguage === "ur" ? "rtl" : "ltr";
    document.title = translateValue(originalTitle);
    try {
      localStorage.setItem("site-language", activeLanguage);
    } catch (error) {
      console.warn("Could not save website language preference.", error);
    }
    document.querySelectorAll("[data-site-language]").forEach((select) => {
      select.value = activeLanguage;
    });
    translateSubtree(document.body);
    document.dispatchEvent(new CustomEvent("site-language-change", { detail: { language: activeLanguage } }));
  }

  function initialize() {
    let savedLanguage = "en";
    try {
      savedLanguage = localStorage.getItem("site-language") || "en";
    } catch (error) {
      console.warn("Could not read website language preference.", error);
    }
    document.querySelectorAll("[data-site-language]").forEach((select) => {
      select.addEventListener("change", () => setLanguage(select.value));
    });
    setLanguage(savedLanguage);
    observer = new MutationObserver((mutations) => {
      mutations.forEach((mutation) => {
        if (mutation.type === "characterData") {
          translateTextNode(mutation.target);
        } else {
          mutation.addedNodes.forEach((node) => translateSubtree(node));
          if (mutation.type === "attributes") translateAttributes(mutation.target);
        }
      });
    });
    observer.observe(document.body, {
      attributes: true,
      attributeFilter: ["placeholder", "title", "aria-label"],
      characterData: true,
      childList: true,
      subtree: true,
    });
  }

  window.siteI18n = {
    setLanguage,
    getLanguage: () => activeLanguage,
    translate: (text) => translateValue(text),
  };
  document.addEventListener("DOMContentLoaded", initialize, { once: true });
})();
