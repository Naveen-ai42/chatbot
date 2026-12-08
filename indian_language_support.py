"""Local response-language packs for India's 22 scheduled languages."""

from __future__ import annotations

INDIAN_LANGUAGE_NAMES: dict[str, str] = {
    "as": "অসমীয়া (Assamese)",
    "bn": "বাংলা (Bengali)",
    "bo": "बड़ो (Bodo)",
    "doi": "डोगरी (Dogri)",
    "gu": "ગુજરાતી (Gujarati)",
    "hi": "हिन्दी (Hindi)",
    "kn": "ಕನ್ನಡ (Kannada)",
    "ks": "کٲشُر (Kashmiri)",
    "kok": "कोंकणी (Konkani)",
    "mai": "मैथिली (Maithili)",
    "ml": "മലയാളം (Malayalam)",
    "mni": "মৈতৈলোন্ (Manipuri)",
    "mr": "मराठी (Marathi)",
    "ne": "नेपाली (Nepali)",
    "or": "ଓଡ଼ିଆ (Odia)",
    "pa": "ਪੰਜਾਬੀ (Punjabi)",
    "sa": "संस्कृतम् (Sanskrit)",
    "sat": "ᱥᱟᱱᱛᱟᱲᱤ (Santali)",
    "sd": "سنڌي (Sindhi)",
    "ta": "தமிழ் (Tamil)",
    "te": "తెలుగు (Telugu)",
    "ur": "اردو (Urdu)",
}

# Each response is deliberately phrased as an acknowledgement, not as a claim
# that the system actually cancelled, tracked, or refunded an order.
_PACKS: dict[str, tuple[str, str, dict[str, str]]] = {
    "as": ("আপোনাৰ {intent} অনুৰোধটো পঞ্জীয়ন কৰিলোঁ{details}। অধিক সহায় লাগিলে জনাব।", "অনুগ্ৰহ কৰি আপুনি কি সহায় বিচাৰে স্পষ্টকৈ কওক।", {"order_status": "অৰ্ডাৰৰ অৱস্থা", "cancel_order": "অৰ্ডাৰ বাতিল", "refund_request": "ধন ঘূৰাই পোৱা", "return_exchange": "ঘূৰাই দিয়া বা সলনি", "delivery_update": "ডেলিভাৰী আপডেট", "account_security": "একাউণ্ট সুৰক্ষা", "product_inquiry": "সামগ্ৰীৰ তথ্য", "technical_support": "কাৰিকৰী সহায়", "human_handoff": "মানৱ সহায়"}),
    "bn": ("আপনার {intent} অনুরোধটি নথিভুক্ত করেছি{details}। আরও সাহায্য লাগলে জানাবেন।", "আপনি কী বিষয়ে সাহায্য চান, দয়া করে স্পষ্ট করে বলুন।", {"order_status": "অর্ডারের অবস্থা", "cancel_order": "অর্ডার বাতিল", "refund_request": "টাকা ফেরত", "return_exchange": "ফেরত বা বদল", "delivery_update": "ডেলিভারি আপডেট", "account_security": "অ্যাকাউন্ট নিরাপত্তা", "product_inquiry": "পণ্যের তথ্য", "technical_support": "প্রযুক্তিগত সহায়তা", "human_handoff": "মানব সহায়তা"}),
    "bo": ("आंनि {intent}नि बाथ्रा लिरनाय जाबाय{details}। गोबां मदद लागोब्ला खावलाय।", "{intent}खौ माबोरै मदद खालामनो नांगौ, फोरमाय।", {"order_status": "अर्डारनि थाथाय", "cancel_order": "अर्डार बायनाय", "refund_request": "रां फिन होनाय", "return_exchange": "फिन होनाय आरो सोलायनाय", "delivery_update": "डेलिभारि अपडेट", "account_security": "एकाउन्ट रैखाथि", "product_inquiry": "आफादनि फोरमायथि", "technical_support": "टेक्निकेल मदद", "human_handoff": "मानसि मदद"}),
    "doi": ("तुआढ़े {intent} आह्ले दरज करी लेई ऐ{details}। होर मदद चाहिदी होऐ तां दस्सो।", "कृपा करियै दस्सो जे तुसें केह् मदद चाहिदी ऐ।", {"order_status": "आर्डर दी स्थिति", "cancel_order": "आर्डर रद्द करना", "refund_request": "पैसे वापस", "return_exchange": "वापस करना जां बदलना", "delivery_update": "डिलीवरी अपडेट", "account_security": "खाते दी सुरक्षा", "product_inquiry": "उत्पाद दी जानकारी", "technical_support": "तकनीकी मदद", "human_handoff": "इंसानी मदद"}),
    "gu": ("તમારી {intent} વિનંતી નોંધાઈ છે{details}. વધુ મદદ જોઈએ તો જણાવો.", "કૃપા કરીને તમને કઈ મદદ જોઈએ છે તે સ્પષ્ટ કરો.", {"order_status": "ઓર્ડરની સ્થિતિ", "cancel_order": "ઓર્ડર રદ", "refund_request": "પૈસા પરત", "return_exchange": "પરત અથવા બદલવું", "delivery_update": "ડિલિવરી અપડેટ", "account_security": "એકાઉન્ટ સુરક્ષા", "product_inquiry": "ઉત્પાદનની માહિતી", "technical_support": "તકનીકી મદદ", "human_handoff": "માનવીય મદદ"}),
    "hi": ("आपका {intent} अनुरोध दर्ज कर लिया है{details}। और मदद चाहिए तो बताइए।", "कृपया बताइए कि आपको किस विषय में मदद चाहिए।", {"order_status": "ऑर्डर की स्थिति", "cancel_order": "ऑर्डर रद्द करना", "refund_request": "पैसे वापस", "return_exchange": "वापसी या बदलाव", "delivery_update": "डिलीवरी अपडेट", "account_security": "खाते की सुरक्षा", "product_inquiry": "उत्पाद की जानकारी", "technical_support": "तकनीकी सहायता", "human_handoff": "मानवीय सहायता"}),
    "kn": ("ನಿಮ್ಮ {intent} ವಿನಂತಿಯನ್ನು ದಾಖಲಿಸಿದ್ದೇವೆ{details}. ಇನ್ನಷ್ಟು ಸಹಾಯ ಬೇಕಿದ್ದರೆ ತಿಳಿಸಿ.", "ನಿಮಗೆ ಯಾವ ಸಹಾಯ ಬೇಕು ಎಂಬುದನ್ನು ದಯವಿಟ್ಟು ಸ್ಪಷ್ಟಪಡಿಸಿ.", {"order_status": "ಆರ್ಡರ್ ಸ್ಥಿತಿ", "cancel_order": "ಆರ್ಡರ್ ರದ್ದು", "refund_request": "ಹಣ ಮರುಪಾವತಿ", "return_exchange": "ಹಿಂತಿರುಗಿಸುವುದು ಅಥವಾ ಬದಲಿಸುವುದು", "delivery_update": "ವಿತರಣೆಯ ಮಾಹಿತಿ", "account_security": "ಖಾತೆಯ ಸುರಕ್ಷತೆ", "product_inquiry": "ಉತ್ಪನ್ನದ ಮಾಹಿತಿ", "technical_support": "ತಾಂತ್ರಿಕ ನೆರವು", "human_handoff": "ಮಾನವ ಸಹಾಯ"}),
    "ks": ("تُہٕندِ {intent} درخواست درج کرنہٕ آمٕژ چھِ{details}۔ مزید مدد خٲطرٕ وٲنِو۔", "مہربٲنی کٔرِتھ واضح کٔرِو زِ تُہۍ کٲہ مدد چھِوان۔", {"order_status": "آرڈرُک حال", "cancel_order": "آرڈر منسوخ", "refund_request": "پیسہٕ واپَس", "return_exchange": "واپَس یا تبدیل", "delivery_update": "ترسیل اپڈیٹ", "account_security": "کھاتُک تحفظ", "product_inquiry": "مصنوعاتٕچ معلومات", "technical_support": "تکنیکی مدد", "human_handoff": "اِنسانی مدد"}),
    "kok": ("तुमची {intent} विनंती नोंद केली आहे{details}. आणखी मदत जाय जाल्यार सांगात.", "तुमकां खंयची मदत जाय तें कृपा करून स्पष्ट करात.", {"order_status": "ऑर्डराची स्थिती", "cancel_order": "ऑर्डर रद्द", "refund_request": "पयशे परत", "return_exchange": "परत वा बदल", "delivery_update": "डिलिवरी अपडेट", "account_security": "खात्याची सुरक्षा", "product_inquiry": "वस्तूची म्हायती", "technical_support": "तांत्रिक मदत", "human_handoff": "मनशाची मदत"}),
    "mai": ("अहाँक {intent} अनुरोध दर्ज कऽ लेल गेल अछि{details}। बेसी मदति चाही तँ कहू।", "कृपया स्पष्ट करू जे अहाँ केँ कोन मदति चाही।", {"order_status": "ऑर्डरक स्थिति", "cancel_order": "ऑर्डर रद्द", "refund_request": "पैसा वापस", "return_exchange": "वापसी वा बदलाव", "delivery_update": "डिलीवरी अपडेट", "account_security": "खाताक सुरक्षा", "product_inquiry": "उत्पादक जानकारी", "technical_support": "तकनीकी सहायता", "human_handoff": "मानवीय सहायता"}),
    "ml": ("നിങ്ങളുടെ {intent} അഭ്യർത്ഥന രേഖപ്പെടുത്തിയിട്ടുണ്ട്{details}. കൂടുതൽ സഹായം വേണമെങ്കിൽ അറിയിക്കുക.", "നിങ്ങൾക്ക് എന്ത് സഹായമാണ് വേണ്ടതെന്ന് ദയവായി വ്യക്തമാക്കൂ.", {"order_status": "ഓർഡർ നില", "cancel_order": "ഓർഡർ റദ്ദാക്കൽ", "refund_request": "പണം തിരികെ", "return_exchange": "തിരികെ നൽകൽ അല്ലെങ്കിൽ മാറ്റൽ", "delivery_update": "വിതരണ വിവരം", "account_security": "അക്കൗണ്ട് സുരക്ഷ", "product_inquiry": "ഉൽപ്പന്ന വിവരം", "technical_support": "സാങ്കേതിക സഹായം", "human_handoff": "മാനുഷിക സഹായം"}),
    "mni": ("নহাক্কী {intent} আবেদন অসি থাখ্রে{details}। মতম অমত্তা হেন্না মতম খংহনবিয়ু।", "করিগুম্বা মতমদা নহাক্কী মতম অদু স্পষ্টনা হায়বিয়ু।", {"order_status": "অর্ডরগী অৱস্থা", "cancel_order": "অর্ডর ক্যানসেল", "refund_request": "মনী হন্না", "return_exchange": "হন্না পীবা নত্রগা হংদোকপা", "delivery_update": "ডেলিভরী আপডেট", "account_security": "একাউন্ট সিকিউরিটি", "product_inquiry": "প্রডাক্টগী ৱারোল", "technical_support": "টেকনিকেল মতম", "human_handoff": "মীওইগী মতম"}),
    "mr": ("तुमची {intent} विनंती नोंदवली आहे{details}. आणखी मदत हवी असल्यास सांगा.", "कृपया तुम्हाला कोणती मदत हवी आहे ते स्पष्ट करा.", {"order_status": "ऑर्डरची स्थिती", "cancel_order": "ऑर्डर रद्द", "refund_request": "पैसे परत", "return_exchange": "परतावा किंवा बदल", "delivery_update": "डिलिव्हरी अपडेट", "account_security": "खात्याची सुरक्षा", "product_inquiry": "उत्पादनाची माहिती", "technical_support": "तांत्रिक मदत", "human_handoff": "मानवी मदत"}),
    "ne": ("तपाईंको {intent} अनुरोध दर्ता गरियो{details}। थप सहयोग चाहिन्छ भने भन्नुहोस्।", "कृपया तपाईंलाई के सहयोग चाहिएको हो स्पष्ट पार्नुहोस्।", {"order_status": "अर्डरको अवस्था", "cancel_order": "अर्डर रद्द", "refund_request": "पैसा फिर्ता", "return_exchange": "फिर्ता वा साट्ने", "delivery_update": "डेलिभरी अपडेट", "account_security": "खाता सुरक्षा", "product_inquiry": "वस्तुको जानकारी", "technical_support": "प्राविधिक सहयोग", "human_handoff": "मानवीय सहयोग"}),
    "or": ("ଆପଣଙ୍କ {intent} ଅନୁରୋଧ ଲିପିବଦ୍ଧ ହୋଇଛି{details}। ଅଧିକ ସହାୟତା ଦରକାର ହେଲେ କୁହନ୍ତୁ।", "ଆପଣ କେଉଁ ସହାୟତା ଚାହୁଁଛନ୍ତି ଦୟାକରି ସ୍ପଷ୍ଟ କରନ୍ତୁ।", {"order_status": "ଅର୍ଡରର ସ୍ଥିତି", "cancel_order": "ଅର୍ଡର ବାତିଲ", "refund_request": "ଟଙ୍କା ଫେରସ୍ତ", "return_exchange": "ଫେରସ୍ତ କିମ୍ବା ବଦଳ", "delivery_update": "ଡେଲିଭରି ଅପଡେଟ", "account_security": "ଖାତା ସୁରକ୍ଷା", "product_inquiry": "ଉତ୍ପାଦ ସୂଚନା", "technical_support": "ବୈଷୟିକ ସହାୟତା", "human_handoff": "ମାନବ ସହାୟତା"}),
    "pa": ("ਤੁਹਾਡੀ {intent} ਬੇਨਤੀ ਦਰਜ ਕਰ ਲਈ ਹੈ{details}। ਹੋਰ ਮਦਦ ਲਈ ਦੱਸੋ।", "ਕਿਰਪਾ ਕਰਕੇ ਦੱਸੋ ਕਿ ਤੁਹਾਨੂੰ ਕਿਸ ਮਦਦ ਦੀ ਲੋੜ ਹੈ।", {"order_status": "ਆਰਡਰ ਦੀ ਸਥਿਤੀ", "cancel_order": "ਆਰਡਰ ਰੱਦ", "refund_request": "ਪੈਸੇ ਵਾਪਸ", "return_exchange": "ਵਾਪਸੀ ਜਾਂ ਬਦਲਾਅ", "delivery_update": "ਡਿਲਿਵਰੀ ਅਪਡੇਟ", "account_security": "ਖਾਤੇ ਦੀ ਸੁਰੱਖਿਆ", "product_inquiry": "ਉਤਪਾਦ ਦੀ ਜਾਣਕਾਰੀ", "technical_support": "ਤਕਨੀਕੀ ਮਦਦ", "human_handoff": "ਮਨੁੱਖੀ ਮਦਦ"}),
    "sa": ("भवतः {intent} निवेदनं लिखितम् अस्ति{details}। अधिका सहायता अपेक्षिता चेत् वदतु।", "कृपया भवतः अपेक्षितां सहायतां स्पष्टं वदतु।", {"order_status": "आदेशस्य स्थितिः", "cancel_order": "आदेशस्य निरसनम्", "refund_request": "धनस्य प्रत्यर्पणम्", "return_exchange": "प्रत्यर्पणं परिवर्तनं वा", "delivery_update": "वितरणस्य सूचना", "account_security": "खातस्य सुरक्षा", "product_inquiry": "उत्पादस्य सूचना", "technical_support": "तान्त्रिकसहायता", "human_handoff": "मानवीय सहायता"}),
    "sat": ("ᱟᱢᱟᱜ {intent} ᱟᱨᱡᱤ ᱚᱞ ᱟᱠᱟᱱᱟ{details}। ᱟᱨ ᱜᱚᱲᱚ ᱞᱟᱹᱠᱛᱤ ᱢᱮᱱᱢᱮ।", "ᱟᱢ ᱚᱠᱟ ᱜᱚᱲᱚ ᱞᱟᱹᱠᱛᱤ ᱠᱟᱱᱟ ᱫᱚᱭᱟ ᱠᱟᱛᱮ ᱚᱠᱛᱚᱭᱢᱮ।", {"order_status": "ᱚᱨᱰᱟᱨ ᱥᱛᱷᱤᱛᱤ", "cancel_order": "ᱚᱨᱰᱟᱨ ᱵᱟᱹᱛᱤᱞ", "refund_request": "ᱯᱟᱹᱭᱥᱟ ᱨᱩᱣᱟᱹᱲ", "return_exchange": "ᱨᱩᱣᱟᱹᱲ ᱵᱟ ᱵᱚᱫᱚᱞ", "delivery_update": "ᱰᱮᱞᱤᱵᱷᱟᱨᱤ ᱟᱯᱰᱮᱴ", "account_security": "ᱠᱷᱟᱛᱟ ᱨᱟᱠᱷᱟ", "product_inquiry": "ᱥᱟᱢᱟᱱ ᱵᱟᱨᱮ ᱵᱟᱨᱤᱠ", "technical_support": "ᱴᱮᱠᱱᱤᱠᱟᱞ ᱜᱚᱲᱚ", "human_handoff": "ᱢᱟᱹᱱᱢᱤ ᱜᱚᱲᱚ"}),
    "sd": ("توهان جي {intent} درخواست درج ڪئي وئي آهي{details}۔ وڌيڪ مدد گهرجي ته ٻڌايو۔", "مهرباني ڪري واضح ڪريو ته توهان کي ڪهڙي مدد گهرجي۔", {"order_status": "آرڊر جي حالت", "cancel_order": "آرڊر رد", "refund_request": "پئسا واپس", "return_exchange": "واپسي يا مٽاسٽا", "delivery_update": "پهچائڻ جي تازه ڪاري", "account_security": "اڪائونٽ جي حفاظت", "product_inquiry": "شئي جي ڄاڻ", "technical_support": "ٽيڪنيڪل مدد", "human_handoff": "انساني مدد"}),
    "ta": ("உங்கள் {intent} கோரிக்கை பதிவு செய்யப்பட்டது{details}. மேலும் உதவி தேவைப்பட்டால் சொல்லுங்கள்.", "எந்த உதவி தேவை என்பதைத் தெளிவாகக் கூறுங்கள்.", {"order_status": "ஆர்டர் நிலை", "cancel_order": "ஆர்டர் ரத்து", "refund_request": "பணம் திரும்ப", "return_exchange": "திருப்பி அளித்தல் அல்லது மாற்றுதல்", "delivery_update": "விநியோகத் தகவல்", "account_security": "கணக்கு பாதுகாப்பு", "product_inquiry": "பொருள் தகவல்", "technical_support": "தொழில்நுட்ப உதவி", "human_handoff": "மனித உதவி"}),
    "te": ("మీ {intent} అభ్యర్థన నమోదు చేశాము{details}. మరింత సహాయం కావాలంటే చెప్పండి.", "మీకు ఏ సహాయం కావాలో దయచేసి స్పష్టంగా చెప్పండి.", {"order_status": "ఆర్డర్ స్థితి", "cancel_order": "ఆర్డర్ రద్దు", "refund_request": "డబ్బు తిరిగి", "return_exchange": "తిరిగి ఇవ్వడం లేదా మార్చడం", "delivery_update": "డెలివరీ సమాచారం", "account_security": "ఖాతా భద్రత", "product_inquiry": "ఉత్పత్తి సమాచారం", "technical_support": "సాంకేతిక సహాయం", "human_handoff": "మానవ సహాయం"}),
    "ur": ("آپ کی {intent} کی درخواست درج کر لی گئی ہے{details}۔ مزید مدد چاہیے تو بتائیں۔", "براہِ کرم واضح کریں کہ آپ کو کس مدد کی ضرورت ہے۔", {"order_status": "آرڈر کی حالت", "cancel_order": "آرڈر منسوخ", "refund_request": "رقم واپس", "return_exchange": "واپسی یا تبدیلی", "delivery_update": "ترسیل کی تازہ کاری", "account_security": "اکاؤنٹ کی حفاظت", "product_inquiry": "مصنوعات کی معلومات", "technical_support": "تکنیکی مدد", "human_handoff": "انسانی مدد"}),
}

INDIAN_RESPONSE_PACKS: dict[str, dict[str, object]] = {
    code: {
        "acknowledgment": acknowledgment,
        "clarification": clarification,
        "intents": intents,
    }
    for code, (acknowledgment, clarification, intents) in _PACKS.items()
}

_CHITCHAT: dict[str, tuple[str, str, str]] = {
    "as": ("নমস্কাৰ! মই আপোনাক কেনেদৰে সহায় কৰিব পাৰোঁ?", "আপোনাক স্বাগতম। আৰু কিবা সহায় লাগিবনে?", "বিদায়! আকৌ সহায়ৰ প্ৰয়োজন হ'লে আহিব।"),
    "bn": ("নমস্কার! কীভাবে সাহায্য করতে পারি?", "স্বাগতম। আর কিছুতে সাহায্য লাগবে?", "বিদায়! প্রয়োজনে আবার আসবেন।"),
    "bo": ("नमस्कार! आं नों माबोरै मदद होनो हागौ?", "नोंथांखौ स्वागत। गोबां मदद नांगौ नामा?", "थांबाय! मदद लागोब्ला फिन फै।"),
    "doi": ("नमस्कार! में तुंदी केह् मदद करी सकना आं?", "तुआढ़ा स्वागत ऐ। होर मदद चाहिदी ऐ?", "अलविदा! लोड़ पौने पर वापस आओ।"),
    "gu": ("નમસ્તે! હું તમને કેવી રીતે મદદ કરી શકું?", "આપનું સ્વાગત છે. બીજી કોઈ મદદ જોઈએ?", "આવજો! જરૂર પડે ત્યારે ફરી આવજો."),
    "hi": ("नमस्ते! मैं आपकी कैसे मदद कर सकता हूँ?", "आपका स्वागत है। क्या किसी और मदद की ज़रूरत है?", "अलविदा! जरूरत पड़े तो फिर आइए।"),
    "kn": ("ನಮಸ್ಕಾರ! ನಾನು ನಿಮಗೆ ಹೇಗೆ ಸಹಾಯ ಮಾಡಲಿ?", "ಸ್ವಾಗತ. ಇನ್ನೇನಾದರೂ ಸಹಾಯ ಬೇಕೇ?", "ವಿದಾಯ! ಸಹಾಯ ಬೇಕಾದಾಗ ಮತ್ತೆ ಬನ್ನಿ."),
    "ks": ("سلام! بہٕ تُہند کِتھ مدد کٔرِتھ ہیکہٕ؟", "تُہند خیر مقدم۔ مزید مدد چھِوان؟", "خدا حافظ! مدد خٲطرٕ وٲپس یِیو۔"),
    "kok": ("नमस्कार! हांव तुमची कशी मदत करूंक शकता?", "स्वागत आसा. आणखी मदत जाय?", "येता! गरज पडली जाल्यार परत येयात."),
    "mai": ("नमस्कार! हम अहाँक कोना मदति कऽ सकैत छी?", "स्वागत अछि। आओर कोनो मदति चाही?", "अलविदा! जरूरत पड़ला पर फेर आउ।"),
    "ml": ("നമസ്കാരം! എങ്ങനെ സഹായിക്കാം?", "സ്വാഗതം. മറ്റെന്തെങ്കിലും സഹായം വേണോ?", "വിട! സഹായം ആവശ്യമെങ്കിൽ വീണ്ടും വരൂ."),
    "mni": ("খুরুমজরী! ঐ করম্না নহাক্কী মতম পাংথোকপা য়াগনি?", "তারাগী মতম পীবগী থাগৎচরি। অতোপ্পা মতম চাইবরা?", "ফাওবী! মতম চাইরবদি হন্না লাকউ।"),
    "mr": ("नमस्कार! मी तुम्हाला कशी मदत करू?", "स्वागत आहे. आणखी काही मदत हवी आहे का?", "निरोप! गरज पडल्यास पुन्हा या."),
    "ne": ("नमस्कार! म तपाईंलाई कसरी सहयोग गर्न सक्छु?", "स्वागत छ। अरू सहयोग चाहिन्छ?", "फेरि भेटौँला! सहयोग चाहिँदा आउनुहोस्।"),
    "or": ("ନମସ୍କାର! ମୁଁ ଆପଣଙ୍କୁ କିପରି ସାହାଯ୍ୟ କରିପାରିବି?", "ସ୍ୱାଗତ। ଆଉ କିଛି ସାହାଯ୍ୟ ଦରକାର କି?", "ବିଦାୟ! ଆବଶ୍ୟକ ହେଲେ ପୁଣି ଆସନ୍ତୁ।"),
    "pa": ("ਸਤ ਸ੍ਰੀ ਅਕਾਲ! ਮੈਂ ਤੁਹਾਡੀ ਕਿਵੇਂ ਮਦਦ ਕਰ ਸਕਦਾ ਹਾਂ?", "ਜੀ ਆਇਆਂ ਨੂੰ। ਹੋਰ ਕੋਈ ਮਦਦ ਚਾਹੀਦੀ ਹੈ?", "ਅਲਵਿਦਾ! ਲੋੜ ਪੈਣ 'ਤੇ ਮੁੜ ਆਓ।"),
    "sa": ("नमस्ते! कथं साहाय्यं कर्तुं शक्नोमि?", "स्वागतम्। अन्यत् साहाय्यम् अपेक्षितम् किम्?", "पुनर्मिलामः! साहाय्यार्थम् आगच्छतु।"),
    "sat": ("ᱡᱚᱦᱟᱨ! ᱪᱮᱞᱠᱟᱛᱮ ᱜᱚᱲᱚ ᱞᱟᱹᱠᱛᱤ ᱢᱮ?", "ᱥᱟᱜᱩᱱ! ᱟᱨ ᱜᱚᱲᱚ ᱞᱟᱹᱠᱛᱤ ᱢᱮ?", "ᱡᱚᱦᱟᱨ! ᱜᱚᱲᱚ ᱞᱟᱹᱠᱛᱤ ᱨᱮ ᱦᱤᱡᱩᱜ ᱢᱮ।"),
    "sd": ("سلام! آئون توهان جي ڪيئن مدد ڪري سگهان ٿو؟", "ڀليڪار. ٻي ڪا مدد گهرجي؟", "خدا حافظ! ضرورت هجي ته ٻيهر اچو۔"),
    "ta": ("வணக்கம்! நான் எப்படி உதவலாம்?", "வரவேற்கிறேன். வேறு ஏதேனும் உதவி வேண்டுமா?", "சென்று வாருங்கள்! தேவைப்பட்டால் மீண்டும் வாருங்கள்."),
    "te": ("నమస్కారం! నేను మీకు ఎలా సహాయం చేయగలను?", "స్వాగతం. ఇంకేమైనా సహాయం కావాలా?", "వెళ్లి వస్తాను! అవసరమైతే మళ్లీ రండి."),
    "ur": ("السلام علیکم! میں آپ کی کیا مدد کر سکتا ہوں؟", "خوش آمدید۔ کیا مزید مدد چاہیے؟", "خدا حافظ! ضرورت ہو تو دوبارہ آئیے۔"),
}

for _code, (_greeting, _gratitude, _farewell) in _CHITCHAT.items():
    INDIAN_RESPONSE_PACKS[_code]["chitchat"] = {
        "greeting": _greeting,
        "gratitude": _gratitude,
        "farewell": _farewell,
    }

INDIAN_INTENT_KEYWORDS: dict[str, dict[str, tuple[str, ...]]] = {
    "as": {"order_status": ("অৱস্থা", "ক'ত"), "cancel_order": ("বাতিল",), "refund_request": ("টকা ঘূৰাই",)},
    "bn": {"order_status": ("অবস্থা", "কোথায়", "কোথায়"), "cancel_order": ("বাতিল",), "refund_request": ("টাকা ফেরত",)},
    "gu": {"order_status": ("સ્થિતિ", "ક્યાં"), "cancel_order": ("રદ",), "refund_request": ("પૈસા પરત",)},
    "hi": {"order_status": ("स्थिति", "कहाँ"), "cancel_order": ("रद्द",), "refund_request": ("पैसे वापस",)},
    "kn": {"order_status": ("ಸ್ಥಿತಿ", "ಎಲ್ಲಿ"), "cancel_order": ("ರದ್ದು",), "refund_request": ("ಹಣ ಮರುಪಾವತಿ",)},
    "ml": {"order_status": ("നില", "എവിടെ"), "cancel_order": ("റദ്ദ്",), "refund_request": ("പണം തിരികെ",)},
    "mr": {"order_status": ("स्थिती", "कुठे"), "cancel_order": ("रद्द",), "refund_request": ("पैसे परत",)},
    "ne": {"order_status": ("अवस्था", "कहाँ"), "cancel_order": ("रद्द",), "refund_request": ("पैसा फिर्ता",)},
    "or": {"order_status": ("ସ୍ଥିତି", "କେଉଁଠି"), "cancel_order": ("ବାତିଲ",), "refund_request": ("ଟଙ୍କା ଫେରସ୍ତ",)},
    "pa": {"order_status": ("ਸਥਿਤੀ", "ਕਿੱਥੇ"), "cancel_order": ("ਰੱਦ",), "refund_request": ("ਪੈਸੇ ਵਾਪਸ",)},
    "ta": {"order_status": ("நிலை", "எங்கே"), "cancel_order": ("ரத்து",), "refund_request": ("பணம் திரும்ப",)},
    "te": {"order_status": ("స్థితి", "ఎక్కడ"), "cancel_order": ("రద్దు",), "refund_request": ("డబ్బు తిరిగి",)},
    "ur": {"order_status": ("حالت", "کہاں"), "cancel_order": ("منسوخ",), "refund_request": ("رقم واپس",)},
}

for _language, _pack in INDIAN_RESPONSE_PACKS.items():
    _labels = _pack["intents"]
    _language_keywords = INDIAN_INTENT_KEYWORDS.setdefault(_language, {})
    for _intent, _label in _labels.items():
        _language_keywords.setdefault(_intent, (str(_label),))

INDIAN_SCRIPT_LANGUAGES: tuple[tuple[str, str], ...] = (
    ("bn", r"[\u0980-\u09FF]"),
    ("gu", r"[\u0A80-\u0AFF]"),
    ("kn", r"[\u0C80-\u0CFF]"),
    ("ur", r"[\u0600-\u06FF]"),
    ("ml", r"[\u0D00-\u0D7F]"),
    ("mni", r"[\uABC0-\uABFF]"),
    ("or", r"[\u0B00-\u0B7F]"),
    ("pa", r"[\u0A00-\u0A7F]"),
    ("sat", r"[\u1C50-\u1C7F]"),
    ("ta", r"[\u0B80-\u0BFF]"),
    ("te", r"[\u0C00-\u0C7F]"),
)
