def T(words, q, *o): return {"words": words.split("|"), "q": q.split("|"), "o": [x.split("|") for x in o]}
TOPICS = {
"ordering": T("order|ordering|buy|shop|cake|ऑर्डर|खरीद", "When someone wants to order, what should happen?|जब कोई ऑर्डर देना चाहे, तो क्या होना चाहिए?",
  "They message you on WhatsApp|वे आपको व्हाट्सऐप पर संदेश भेजें", "They fill in an order form|वे ऑर्डर फ़ॉर्म भरें", "They order and pay on the website|वे वेबसाइट पर ही ऑर्डर और भुगतान करें"),
"payment": T("payment|pay|upi|भुगतान|पेमेंट", "How should money be collected?|पैसे कैसे लिए जाएँ?",
  "Cash on delivery or at the shop|डिलीवरी पर या दुकान पर नकद", "A UPI QR code is shown|यूपीआई क्यूआर कोड दिखाया जाए", "Online checkout with card and UPI|कार्ड और यूपीआई से ऑनलाइन भुगतान"),
"booking": T("book|booking|appointment|class|classes|बुकिंग|अपॉइंटमेंट", "How should someone book a slot?|कोई समय कैसे बुक करे?",
  "By calling or messaging you|आपको कॉल या संदेश करके", "By sending a request that you confirm|अनुरोध भेजकर, जिसे आप पक्का करें", "By picking a free time that books instantly|खाली समय चुनकर, जो तुरंत बुक हो जाए"),
"login": T("login|account|sign in|members|लॉगिन|खाता", "Who needs to log in?|लॉगिन किसे करना होगा?",
  "Nobody|किसी को नहीं", "Only you, to edit content|सिर्फ़ आपको, सामग्री बदलने के लिए", "Your customers too|आपके ग्राहकों को भी"),
"design": T("simple|modern|good|nice|attractive|professional|सिंपल|अच्छा|सुंदर|आसान", "What does the look you want mean to you?|आप जैसा रूप चाहते हैं, उसका आपके लिए क्या मतलब है?",
  "Few pages with very little on them|कम पन्ने और उन पर बहुत कम चीज़ें", "Bright, with large photos|रंगीन, बड़ी तस्वीरों के साथ", "Formal, like an established company|औपचारिक, किसी पुरानी कंपनी जैसा"),
"mobile": T("mobile|responsive|phone|मोबाइल|फ़ोन", "Which screens must it work well on?|यह किन स्क्रीन पर अच्छी तरह चलनी चाहिए?",
  "Mainly phones|मुख्य रूप से फ़ोन पर", "Phones and computers|फ़ोन और कंप्यूटर पर", "Phones, tablets and computers|फ़ोन, टैबलेट और कंप्यूटर पर"),
"pages": T("page|pages|पेज|पन्ने", "How many pages do you expect?|आप कितने पन्ने चाहते हैं?",
  "One long page|एक लंबा पन्ना", "About three to five pages|लगभग तीन से पाँच पन्ने", "More than five pages|पाँच से ज़्यादा पन्ने"),
"content": T("photo|photos|content|text|logo|फोटो|तस्वीर", "Who provides the text and photos?|लिखित सामग्री और तस्वीरें कौन देगा?",
  "You provide everything|सब कुछ आप देंगे", "You give photos, the builder writes the text|तस्वीरें आप देंगे, लेख बनाने वाला लिखेगा", "The builder arranges both|दोनों का इंतज़ाम बनाने वाला करेगा"),
"deadline": T("deadline|urgent|soon|week|month|today|जल्दी|हफ्ते|महीने", "When must it be ready?|यह कब तक तैयार होनी चाहिए?",
  "Within one week|एक हफ़्ते के अंदर", "Within two to four weeks|दो से चार हफ़्तों में", "There is no fixed date|कोई तय तारीख नहीं है"),
}
CORE = ["pages", "content", "deadline"]
