# Scam and Clickbait Patterns (T2)

Owner: Member 3 · Version 1.0 · 2026-12-09 · Feeds: backend prompt (B4), test set (T4)
Verdict definitions: [`docs/rubric.md`](../docs/rubric.md)

Every scam category below is based on a **documented case or official warning**
in Nepal (links in each section). Phrases are given in three forms because
users post in all three:

- **NE**: Devanagari Nepali
- **ROM**: Romanized Nepali (Nepali in Latin letters, common on Facebook/TikTok/Viber)
- **EN**: English

Phrases are *signals*, not proof. A single phrase never decides a verdict; the
combination with a **request** (pay, OTP, link, install) is what makes a scam.
Each section also lists **look-alikes that are NOT scams**, to keep false alarms down.

---

## Part A: Scam patterns (→ `likely_scam`)

### A1. Wallet / bank impersonation and OTP theft
Fraudsters pose as eSewa, Khalti, IME Pay, ConnectIPS or a bank, often with a
caller ID renamed "eSewa Service Center", and ask for the OTP "to deposit a bonus"
or "to fix your account".

| Form | Phrases |
|---|---|
| NE | "तपाईंको खातामा बोनस/क्यासब्याक आएको छ", "OTP/कोड भन्नुहोस्", "खाता बन्द हुँदैछ", "KYC अपडेट गर्नुहोस्", "ईसेवा सर्भिस सेन्टरबाट बोलेको" |
| ROM | "OTP pathaunu hola", "code bhannus", "account block hudai cha", "KYC update garnus", "esewa service center bata", "cashback claim garna link ma click" |
| EN | "verify your account", "your wallet will be suspended", "share the 6-digit code", "claim cashback" |

Red flags: any request for OTP / MPIN / password; link to a domain that is not `esewa.com.np` / `khalti.com`; urgency ("within 30 minutes").
Not a scam: a real bank SMS that only *informs* ("Rs 500 debited") and asks for nothing.
Evidence: [Kathmandu Post, Cyber Bureau phishing warning, 2025-06-02](https://kathmandupost.com/national/2025/06/02/cyber-bureau-warns-of-phishing-scams-targeting-bank-and-digital-wallet-users) · [Kathmandu Post, phishing warning, 2025-04-11](https://kathmandupost.com/national/2025/04/11/cyber-bureau-warns-internet-users-of-rising-cases-of-phishing) · [Ratopati English, fake eSewa employee arrested](https://english.ratopati.com/story/67150/fraudster-arrested-for-impersonating-e-service-employee)

### A2. Prize / lottery / lucky draw that requires a fee
"You won" a lottery (often "Kaun Banega Crorepati", Ncell/NTC "lucky draw", or a
Facebook "live session online package"), but you must pay tax, delivery or
processing first.

| Form | Phrases |
|---|---|
| NE | "तपाईंले चिठ्ठा/लक्की ड्र जित्नुभएको छ", "पुरस्कार लिन पहिले शुल्क तिर्नुहोस्", "कर/डेलिभरी चार्ज", "अनलाइन प्याकेज किन्नुहोस्" |
| ROM | "lucky draw ma tapai winner", "prize lina pahila charge tirnus", "KBC lottery", "online package kinnus ra jitnus" |
| EN | "congratulations you won", "pay processing fee to release prize", "KBC lucky draw" |

Red flags: pay-to-receive; WhatsApp/Imo number instead of an official site; prize you never entered for.
Not a scam: a known brand's promotion where you buy a product and may win (e.g. energy-drink campaigns reported in Nepali Times) with no fee to claim.
Evidence: [Himalayan Times, police warn against online lottery scam](https://thehimalayantimes.com/nepal/nepal-police-warns-against-online-lottery-scam) · [eKantipur, Kathmandu police 7-point request, 2025-11-20](https://ekantipur.com/national/2025/11/20/en/police-make-seven-point-request-to-avoid-online-fraud-46-19.html) · [Himalayan Times, internet users warned against lottery scams](https://thehimalayantimes.com/kathmandu/internet-users-warned-against-lottery-scams/)

### A3. Fake foreign jobs and visas
Facebook ads for Qatar, UAE, Malaysia, Japan, Korea (E-7), Israel, Europe jobs with
"no interview", "guaranteed visa", fees to a personal account, no licensed
manpower company named.

| Form | Phrases |
|---|---|
| NE | "अन्तर्वार्ता बिना कतार", "भिसा ग्यारेन्टी", "छिटो उडान", "अग्रिम रकम पठाउनुहोस्", "सिट सीमित" |
| ROM | "interview bina Qatar", "visa guarantee", "Korea E7 direct", "advance pathaunus", "seat limited cha", "inbox garnus" |
| EN | "no interview", "100% visa", "free ticket", "limited seats, apply now" |

Red flags: no licence number of a manpower company; payment to an individual; destination or salary that sounds too good; only a WhatsApp number.
Not a scam: a demand letter published by the Department of Foreign Employment (`dofe.gov.np`) or a licensed agency with its licence number.
Evidence: [Hamro Patro, Facebook job scam arrests (Qatar, no interview)](https://www.hamropatro.com/en/news/detail/5429191868753844) · [eKantipur, Rs 7 million foreign employment fraud, 2026-10-31](https://ekantipur.com/national/2026/10/31/en/two-arrested-for-defrauding-7-million-rupees-under-the-lure-of-foreign-employment-00-06.html)

### A4. Investment, money doubling, hyper funds, task apps
"Daily 3–5% return", "double in 30 days", crypto/forex signals, "part-time job:
like videos and earn", app-based "hyper funds" that ask for more "tax" before withdrawal.

| Form | Phrases |
|---|---|
| NE | "पैसा दोब्बर", "दैनिक ५% नाफा", "जोखिम शून्य", "घरमै बसेर कमाउनुहोस्", "निकाल्न पहिले कर तिर्नुहोस्" |
| ROM | "paisa double", "daily income guarantee", "risk free", "ghar baser kamaunus", "task complete garera paisa", "withdraw garna tax" |
| EN | "guaranteed returns", "double your money", "risk-free", "work from home, earn daily" |

Red flags: guaranteed return; recruitment bonus for bringing friends; withdrawal blocked until you pay.
Evidence: [eKantipur, NRB warns of digital financial fraud, 2025-04-08](https://ekantipur.com/business/2025/04/08/en/rashtra-banks-request-to-be-vigilant-about-financial-fraud-through-digital-means-03-50.html) · [myRepublica, NRB cautions against hyper funds](https://myrepublica.nagariknetwork.com/news/nrb-cautions-public-against-possible-cheating-by-hyper-funds-and-network-marketing) · [ShareSansar, NRB warns against online betting, 2026-12-01](https://www.sharesansar.com/newsdetail/nrb-warns-public-against-online-betting-gambling-and-financial-fraud-risks-2026-12-01)

### A5. Fake disaster / relief donation appeals
After floods, landslides or earthquakes, fake pages collect money through personal
wallet numbers or QR codes.

| Form | Phrases |
|---|---|
| NE | "बाढीपीडितलाई सहयोग गर्न यो QR मा पठाउनुहोस्", "व्यक्तिगत ईसेवा नम्बर", "तुरुन्त सहयोग" |
| ROM | "badhi pidit lai sahayog", "yo QR ma pathaunus", "esewa no. 98XXXXXXXX" |
| EN | "donate to flood victims via this QR", "urgent help needed" |

Red flags: a personal number instead of the Prime Minister Disaster Relief Fund or a registered organisation; new page with few posts.
Evidence: [Kathmandu Post, police warn of scams targeting flood relief donations, 2026-08-27](https://kathmandupost.com/national/2026/08/27/nepal-police-warn-of-scams-targeting-flood-relief-donations) · [Onlinekhabar English, Cyber Bureau warns of disaster relief scams](https://english.onlinekhabar.com/cyber-bureau-warns-public-of-disaster-relief-scams.html)

### A6. Fake product / service offers
Unauthorised services (e.g. "lifetime Starlink internet in Nepal for Rs 20,000"), very
cheap phones, fake online shops that take advance payment.

Phrases: NE "सस्तोमा", "अग्रिम भुक्तानी", "स्टक सीमित"; ROM "advance pay garnus", "cash on delivery chaina"; EN "lifetime", "limited stock", "advance payment only".
Red flags: service not licensed in Nepal (check `nta.gov.np`); advance payment to a personal wallet; page created recently.
Evidence: [Kathmandu Post, Cyber Bureau warns against fraudulent online ads, 2025-01-01](https://kathmandupost.com/national/2025/01/01/cyber-bureau-warns-public-against-fraudulent-online-ads-1735746334)

### A7. Hacked account asking friends for money
A friend's Messenger/WhatsApp/Viber account, now controlled by a scammer, asks for
urgent money or a code that was "sent by mistake".

Phrases: ROM "ali urgent cha, 5000 pathaideu na, bholi firta dinchu", "mero number ma code ayo, pathaideu"; NE "अलि अप्ठ्यारो पर्‍यो, तुरुन्त पैसा चाहियो".
Red flag: unusual request + refusal to talk on a call.
Evidence: [Kathmandu Post, Cyber Bureau phishing warning (WhatsApp takeovers)](https://kathmandupost.com/national/2025/04/11/cyber-bureau-warns-internet-users-of-rising-cases-of-phishing)

### A8. Malicious app / file
"Install this app for the government allowance / loan / exam result", `.apk` or `.exe` links.
Phrases: ROM "yo app download garnus", "apk link"; EN "download to check your result/loan".
Evidence: [Onlinekhabar English, cyber fraud surges targeting Nepalis](https://english.onlinekhabar.com/cyber-fraud-surges-targeting-nepalis.html)

---

## Part B: Misinformation and clickbait patterns (→ `uncertain` or `likely_false`)

These are not scams (no one asks for money) but they are the common shapes of
false or misleading content found by Nepali fact-checkers in 2024–2026.

| ID | Pattern | Typical phrases | Usually leads to |
|---|---|---|---|
| B1 | **Old event shown as new** (2015 earthquake, 2024 Kathmandu flood shown as "today") | "आज", "हालै", "भर्खरै", "aja ko", "live" | `likely_false` |
| B2 | **Other country shown as Nepal** (Chile flood as Budhi Gandaki, Surat as Butwal, Uttarakhand as Rasuwa, Darjeeling as Pokhara) | "नेपालको", place name + "हेर्नुहोस्" | `likely_false` |
| B3 | **AI-generated scene or voice** (AI paddy in Darchula, AI landslide on Muglin road, AI speeches of leaders) | "भिडिओ हेर्नुहोस्", "अचम्म", "विश्वास गर्नुहोस् वा नगर्नुहोस्" | `likely_false` (if confirmed), else `uncertain` |
| B4 | **Fabricated political event** (leader arrested, leader left party, party caught with cash) | "पक्राउ", "भागे", "पार्टी छोडे", "पैसा बरामद" without outlet | `likely_false` if fact-checked, else `uncertain` |
| B5 | **Share pressure** | "सेयर गर्नुहोस्", "डिलिट हुनुअघि हेर्नुहोस्", "share before deleted", "sab lai share garnus", "मिडियाले देखाउँदैन" | lowers score |
| B6 | **Vague source** | "सुनियो रे", "विश्वस्त स्रोत", "suniyo re", "bhanxan", "they say" | `uncertain` |
| B7 | **Fake forecasts / notices** (heavy rain warnings with old audio, fake school-closure or bandh notices) | "भारी वर्षा हुँदैछ", "विद्यालय बन्द", "सूचना" without issuing body | `uncertain`; `likely_false` if DHM/ministry denies |
| B8 | **Health miracle** | "क्यान्सर निको", "डाक्टरले भन्दैनन्", "100% cure", "bina ausadhi" | `likely_false` |
| B9 | **Communal / religious provocation** (e.g. mass-conversion claims after disasters) | emotional appeals about a group | `likely_false` if fact-checked; always neutral wording |
| B10 | **Clickbait headline** | "हेर्नुहोस् के भयो", "अन्तिममा रुवाउने", "you won't believe", "BREAKING" with no detail | lowers score; alone → `uncertain` |

Evidence for B1–B9: [Nepal Factcheck](https://nepalfactcheck.org) and [NepalCheck](https://nepalcheck.org) articles linked in `test_set.csv` (`evidence_url` column).

---

## Part C: Prompt-ready block (for Member 2, B4)

Copy this into the system prompt. It is short on purpose; the full lists above are for humans and evaluation.

```text
SCAM SIGNALS (verdict likely_scam, scam_flag true) — need a REQUEST plus a pretext:
- Asks for OTP, PIN, MPIN, password, citizenship/bank details (often posing as eSewa, Khalti, IME Pay, ConnectIPS, a bank, Nepal Telecom, Ncell).
- "You won" a lottery/lucky draw/KBC, but must pay a fee, tax or delivery charge first.
- Foreign job or visa with "no interview", "guaranteed visa", advance payment to a personal wallet, no licensed manpower company.
- Guaranteed returns, money doubling, hyper funds, task/like-and-earn apps, withdrawal blocked until you pay.
- Disaster-relief or charity appeal using a personal wallet number or QR code.
- Install an .apk/unknown app, or click a look-alike/shortened link to claim or verify.
- A friend's account suddenly asking for urgent money or a code.
NOT scams: news articles that report on scams; known-brand promotions with no fee/OTP; official notices on .gov.np sites.

MISINFORMATION SIGNALS (lower score; likely_false only with a contradicting source):
- Old disaster/event footage described as "today/recent"; other countries described as Nepal; AI-generated scenes or voices.
- Dramatic political claims (arrest, defection, cash seized) with no trusted outlet reporting them.
- "Share before deleted", "media won't show this", "suniyo re", vague sources, health miracle cures.
Text may be Nepali (Devanagari), Romanized Nepali, English, or mixed. Treat all three equally.
```
