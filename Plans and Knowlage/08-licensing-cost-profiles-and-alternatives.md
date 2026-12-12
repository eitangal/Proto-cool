# 08 — רשיונות חיצוניים, פרופילי עלות, חיסכון ואלטרנטיבות לוועד יישוב

> **Doc Status:** `Verified (Reference Analysis)` | **Last Updated:** `2026-12-12`  
> **Related:** [00-PLAN-INDEX.md](./00-PLAN-INDEX.md) · [01-vision-personas-and-scenarios.md](./01-vision-personas-and-scenarios.md) · [02-architecture-custody-and-compliance.md](./02-architecture-custody-and-compliance.md) · [06-creative-backlog.md](./06-creative-backlog.md) · [07-google-consumer-terms-vs-israeli-law.md](./07-google-consumer-terms-vs-israeli-law.md) · [ממשל, רגולציה ומידע ביישובים וועדים.md](./ממשל,%20רגולציה%20ומידע%20ביישובים%20וועדים.md)

---

## 1. מטרת המסמך וגבולות הדיון

מסמך זה ממפה את **הרשיונות והשירותים החיצוניים** הנדרשים לוועד יישוב לצורך הפעלת התרחישים המתוארים בארכיטקטורת **Proto-cool / CommitteeOS** (תשתית Google Workspace, Gemini API ושירותים משלימים) — **ללא עלות ההטמעה והמנוי של מערכת CommitteeOS עצמה**.

המסמך כולל:
1. מיפוי מדויק של הרשיונות הנדרשים בפועל מול רכיבים שאינם דורשים רישוי נוסף.
2. ארבעה **פרופילי עלות** לפי כמות משתמשים, רמת שימוש ודרישות ציות.
3. חמשת הגורמים המרכזיים המכפילים או מקטינים את העלות.
4. המלצות מעשיות ל**חיסכון בתוך אקוסיסטם גוגל** (ללא שינויי קוד).
5. השוואת **שירותים אלטרנטיביים** לכל שכבה (תשתית ענן, מודלי AI, תמלול, דיוור וגיבוי) והשלכותיהם הטכניות והמשפטיות.

> **הנחות חישוב (נכון לדצמבר 2026):**
> - התמחור בדולר ארה"ב מומר לשקלים לפי שער של **~3.32 ₪ לדולר** ([בנק ישראל](https://www.boi.org.il/en/economic-roles/financial-markets/exchange-rates/) / [Xe](https://www.xe.com/currencyconverter/convert/?Amount=1&From=USD&To=ILS)).
> - המחירים המוצגים הם לפני מע"מ ישראלי / עמלות המרת מט"ח ככל שחלות.

---

## 2. מיפוי שכבות הרישוי והשירותים החיצוניים

### 2.1 Google Workspace (אחסון, דוא"ל ארגוני, Drive ו־CDPA)

בהתאם לניתוח ב־[07-google-consumer-terms-vs-israeli-law.md](./07-google-consumer-terms-vs-israeli-law.md), **ועד מקומי סטטוטורי** הוא **גוף ציבורי** הכפוף אוטומטית ל**רמת אבטחה בינונית** (גם בפחות מ־10 מורשי גישה). שימוש בחשבון `@gmail.com` חינמי אינו עומד בדרישות תקנות אבטחת מידע (תקנה 15, תקנה 10, תקנות 8–9), תקנות העברת מידע לחו"ל, חוק הארכיונים וחוק חופש המידע.

| מהדורה | מחיר שנתי למשתמש/חודש | מחיר גמיש (חודשי) למשתמש | אחסון משותף (Pooled) | יכולות מפתח ורגולציה רלוונטיות לוועד |
| :--- | :---: | :---: | :---: | :--- |
| **Business Starter** | **\$7** (~23.2 ₪) | \$8.40 (~27.9 ₪) | 30 GB למשתמש | דוא"ל בדומיין הוועד, 2,000 מיילים/יום, Shared Drives בסיסי, 2FA, CDPA. **ללא Google Vault** וללא שליטה מתקדמת בהרשאות ברירת מחדל של Shared Drives. |
| **Business Standard** | **\$14** (~46.5 ₪) | \$16.80 (~55.8 ₪) | 2 TB למשתמש | שליטה מלאה בהגדרות שיתוף של Shared Drives, הקלטת ישיבות Meet (עד 150 משתתפים), יכולות Gemini מורחבות ב־Docs/Gmail/Drive. **ללא Google Vault.** |
| **Business Plus** | **\$22** (~73.0 ₪) | \$26.40 (~87.6 ₪) | 5 TB למשתמש | כולל **Google Vault** (מדיניות שימור לצמיתות לחוק הארכיונים 1955, Legal Hold, חיפוש וייצוא לחוק חופש המידע) + ניהול נקודות קצה מתקדם. |
| **Workspace for Nonprofits** | **\$0** (חינם) | — | 100 TB משותף לארגון | זמין **רק לעמותה/חל"צ רשומה** שעוברת אימות; **ועד מקומי (גוף ציבורי) מוחרג ואינו זכאי.** |

> **שתי מגבלות קריטיות בתמחור Google Workspace:**
> 1. **אחידות מהדורה בדומיין:** גוגל מחייבת שכל המשתמשים באותו דומיין (בחבילות Business) יהיו על אותה מהדורה — לא ניתן לרכוש `Plus` רק למזכירה ו־`Starter` לשאר החברים באותו חשבון.
> 2. **שמירת לוגי ביקורת של גוגל ל־6 חודשים:** רוב לוגי הפעילות (Drive/Gmail/Login) נשמרים בקונסולת גוגל ל־6 חודשים בלבד. עמידה בדרישת **24 חודשים** בתקנה 10 נשענת על יומני ה־`audit_logs` של CommitteeOS עצמה בתוספת ייצוא תקופתי של לוגי גוגל (או מהדורות Enterprise עם BigQuery Export).

### 2.2 Gemini API — מפתח BYOK ארגוני (ולא מנוי AI אישי למשתמש)

באפיון המערכת ([02-architecture-custody-and-compliance.md](./02-architecture-custody-and-compliance.md)), אין צורך במנוי Gemini בתשלום לכל חבר ועד. הוועד מנפיק **מפתח Gemini Developer API יחיד** (Google AI Studio המקושר לחשבון Cloud Billing):

- **חובת Paid Tier (תשלום לפי שימוש) ולא Free Tier:** לפי [תנאי Gemini API](https://aistudio.google.com/docs/terms), בשכבה החינמית גוגל רשאית להשתמש בפרומפטים ובקבצים לאימון ולסקירה אנושית — **אסור לשימוש במידע ציבורי/אישי של תושבים**. רק ב־**Paid Tier** התכנים אינם משמשים לאימון ומכוסים ב־DPA.
- **תעריפי מודלי הברירת המחדל באפיון (דצמבר 2026):**
  - `gemini-4-hydrogen` (RAG, דוחות ו־Guardrails): **\$1.50 למיליון טוקני קלט**, **\$7.50 למיליון טוקני פלט**.
  - `gemini-embedding-2` (אינדוקס טקסט ותמונות שטח): **\$0.20 למיליון טוקני טקסט** (כ־\$0.00012 לתמונה).
  - `gemini-2.5-flash-lite` (אופציונלי לסיווג ותיוג קל): **\$0.10 קלט / \$0.40 פלט** למיליון טוקנים.
- **משמעות העלות:** בזכות הארכיטקטורה האפימרית (`_system_index/index_bundle.db` ב־Drive ושליחת מקטעי RAG ממוקדים בלבד), עלות ה־AI השוטפת היא **שקלים בודדים עד עשרות שקלים בחודש** — פחות מ־10% מעלות הרישוי.

### 2.3 שירותים משלימים ("שירותים אחרים" בתרחישים)

| רכיב בתרחישים | אופן המימוש בארכיטקטורה | עלות חיצונית |
| :--- | :--- | :--- |
| **שם מתחם (`.org.il` / `.co.il`) + DNS** | נדרש ל־Workspace עצמאי + רשומות `SPF/DKIM/DMARC` | **~75–120 ₪/שנה** (~7–10 ₪/חודש); DNS ב־Cloudflare Free: **0 ₪**. *(0 ₪ אם המועצה מספקת תת־דומיין).* |
| **כניסת משתמשים (Email OTP)** | נשלח דרך ה־Gmail API של הוועד (עד 2,000/יום ב־Workspace) | **0 ₪** — ללא ספק SMS חיצוני. |
| **התראות ודוחות במייל** | נשלח מתיבת הוועד המוגדרת ב־Gmail API | **0 ₪** — כלול במכסת ה־Workspace. |
| **הפצת WhatsApp (`BL-16`)** | פורמטר הודעה מובנית להעתקה ידנית לערוץ חד־כיווני | **0 ₪** — ללא WhatsApp Business API בתשלום. |
| **תמלול ישיבות אודיו (`BL-07` — עתידי)** | דרך מפתח ה־Gemini BYOK או כלי חיצוני (כגון IvreetMeet) | דרך Gemini / קוד פתוח: **0–15 ₪/חודש**; כלי מסחרי: חינם עד 120 דק'/חודש, או **79–299 ₪/חודש**. |
| **גיבוי בלתי תלוי לארכיון** | הורדה מוצפנת מקומית או כלי גיבוי SaaS ייעודי ל־Workspace | כונן מקומי: **0 ₪**; Cloud Storage Archive: שקלים בודדים; SaaS צד ג': **~(\$2–\$4) למשתמש/חודש**. |
| **DPO (ממונה הגנת פרטיות)** | חובה סטטוטורית לוועד מקומי — רצוי ממונה משותף באשכול/מועצה | **פריט ייעוץ/מועצה נפרד** (לא רישיון תוכנה). |

---

## 3. ארבעה פרופילי שימוש וגודל ועד (השוואת סדרי גודל)

| פרופיל | קהל יעד ואופי שימוש | משתמשי מערכת | רשיונות Workspace משולמים | מהדורה | שימוש חודשי ב־Gemini API | שירותים נוספים | **סה"כ חודשי (ללא CommitteeOS)** | **סה"כ שנתי משוער** |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **א. רזה / פיילוט היברידי** | יישוב קטן או שלב פיילוט; רוב חברי הוועד מתחברים ב־OTP ממייל קיים | 6–8 | **2** (תיבת ארכיון `archive@` + מזכירות) | `Starter` (\$7) | קל (~50–100 שאילתות, 3 דוחות, ~30 מסמכים): **~5 ₪** (\$1.5) | דומיין (~8 ₪) | **~60 ₪** *(עמותה זכאית Nonprofits: ~15 ₪)* | **~720 ₪** |
| **ב. יישוב פעיל סטנדרטי (מודל כפר מעש)** | ועד מקומי של ~800–1,500 תושבים; תיבה ארגונית לכל בעל תפקיד ומבקר | 10–12 | **12** (חברי ועד, מזכיר, גזבר, ראשי תחומים, מבקר) | `Starter` (\$7) או `Standard` (\$14) | בינוני (~400 שאילתות, 12 דוחות, 40 דיווחי שטח + תמונות, חוקי Gmail): **~25–40 ₪** (\$8–\$12) | דומיין (~8 ₪) | **Starter: ~315–330 ₪**<br>**Standard: ~595–610 ₪** | **~3,800 ₪**<br>**~7,200 ₪** |
| **ג. יישוב מוקפד־ציות + Vault** | רגישות משפטית/תב"ע/חופש מידע גבוהה; שימור Vault, ניהול מכשירים וניתוחי BI כבדים | 15 | **15** (כל הפעילים + תיבות תפקיד) | `Plus` (\$22 כולל Vault) | אינטנסיבי (~1,000 שאילתות, 30 דוחות, BI + תמלול 2–4 שעות אודיו): **~85–150 ₪** (\$25–\$45)* | דומיין (~8 ₪) + אופצ' גיבוי SaaS (~150 ₪) | **~1,190–1,400 ₪** | **~14,300–16,800 ₪** |
| **ד. יישוב דו־ישותי ("שני כובעים, שני ספרים")** | מושב/יישוב המפריד ועד מקומי + אגודה שיתופית ל־2 Tenants נפרדים | 20–25 (חפיפה חלקית בין הגופים) | **22–25** (מפוצלים בין 2 הישויות/דומיינים) | `Starter` (\$7) עד `Standard` (\$14) | שני מפתחות BYOK נפרדים: **~50–100 ₪** (\$15–\$30) | 2 דומיינים (~16 ₪) | **Starter: ~580–700 ₪**<br>**Standard: ~1,090–1,280 ₪** | **~7,000–8,400 ₪**<br>**~13,100–15,300 ₪** |

*\* הערה לפרופיל ג': קליטה חד־פעמית של ארכיון היסטורי בן 10 שנים (~5,000–10,000 עמודים) מוסיפה עלות עיבוד ואינדוקס חד־פעמית של כ־**\$25–\$60 (~85–200 ₪)**.*

---

## 4. חמשת הגורמים המרכזיים המשפיעים על העלות

1. **שיטת הרישוי פר־משתמש (תיבה לכולם מול OTP + תיבת ליבה):** אחראית ל־**85%–95%** מהפער בין הפרופילים. מכיוון שההזדהות ל־CommitteeOS היא באמצעות Email OTP, מספר רשיונות ה־Workspace נקבע לפי השאלה לכמה מתנדבים פותחים תיבת מייל ארגונית נפרדת.
2. **קפיצת מדרגה אחידה של המהדורה (`Starter` → `Standard` → `Plus`):** הצורך ב־Google Vault לבעל תפקיד אחד גורר שדרוג של כל המשתמשים בדומיין מ־\$7 ל־\$22 (הכפלה פי 3.1).
3. **חסות המועצה האזורית או זכאות עמותה:** הקצאת תיבות תחת דומיין המועצה האזורית (לוועד מקומי) או אימות `Nonprofits` (לעמותה) מורידות את רכיב הרישוי ל־0 ₪.
4. **הפרדת ישויות ("שני כובעים, שני ספרים"):** חובת ההפרדה בין ספר הפרוטוקולים וה־Drive של הוועד המקומי לבין האגודה השיתופית מחייבת שתי סביבות נפרדות — ועשויה להגדיל את כמות הרישיונות במקרה של בעלי תפקידים כפולים.
5. **יעילות ה־AI בארכיטקטורה:** מכיוון שהחיפוש וה־Embeddings נשמרים ב־Drive של הדייר ונשלחים ל־Gemini רק מקטעי הקשר רלוונטיים, היקף הטוקנים החודשי נמוך מאוד (לרוב 5–150 ₪/חודש).

---

## 5. המלצות לחיסכון מיידי באקוסיסטם גוגל (ללא שינוי קוד)

1. **בקשת הקצאת תיבות ודומיין מהמועצה האזורית:** פתרון 0 ₪ המועדף משפטית ותפעולית לוועדים מקומיים.
2. **מודל "ליבת תיבות + Google Groups + Cloud Identity Free":**
   - רכישת **2–3 רשיונות `Business Starter`** בלבד (`archive@`, מזכירות, יו"ר).
   - הקמת כתובות תפקיד ותחומים חינמיות באמצעות **Google Groups / Aliases** (`tash@`, `bitachon@`, `vaad@`).
   - שימוש ב־**Cloud Identity Free** (עד 50 זהויות מנוהלות בחינם בדומיין — 2FA וניתוק הרשאות מרכזי ללא תיבת מייל אישית) לצד כניסת **Email OTP** ל־CommitteeOS.
   - *תנאי ציות:* יש לוודא שמסמכים ומידע רגיש אינם מופצים לתיבות `@gmail.com` פרטיות של חברי הוועד, אלא נצרכים רק בתוך המערכת.
3. **הישארות ב־`Starter` (\$7) במקום `Plus` (\$22) באמצעות גיבוי ושימור חלופיים:** להסתמך על נעילת השימור (`permanent`) ו־`audit_logs` של CommitteeOS, ובמקביל לייצא לוגים של גוגל אחת לחצי שנה ולבצע גיבוי תקופתי לכונן מוצפן (0 ₪) או ל־**Cloud Storage Archive** (אגורות לגיגה־בייט).
4. **פיצול חכם לעמותה זכאית:** אם ליישוב עמותת תרבות/קהילה רשומה, להעביר את פעילותה ל־`Google Workspace for Nonprofits` (0 ₪).
5. **הוזלת Gemini API ב־50%–85%:**
   - הפעלת **Batch API** (הנחה של 50%) בקליטת ארכיון היסטורי ובחילוץ BI לילי (`gemini-4-hydrogen` יורד ל־\$0.75/\$3.75; `gemini-embedding-2` יורד ל־\$0.10).
   - **Model Tiering:** שימוש ב־`gemini-2.5-flash-lite` (\$0.10/\$0.40) לסיווג תיקיות, תיוג דיווחי שטח ו־Guardrails פשוטים, ושמירת `gemini-4-hydrogen` לשאלות RAG ודוחות מורכבים.
   - סינון Regex דטרמיניסטי מקומי (ת"ז/טלפונים) לפני פנייה למודל שפה.
6. **חוזה שנתי ב־Workspace:** חוסך ~17% ביחס למסלול גמיש (Monthly Flexible).

---

## 6. שירותים אלטרנטיביים והשוואה לפי שכבה

### 6.1 חלופות ל־Google Workspace (אחסון, דוא"ל ו־DPA)

| שירות אלטרנטיבי | עלות משוערת (דצמבר 2026) | יתרונות | חסרונות והתאמה ל־Proto-cool |
| :--- | :--- | :--- | :--- |
| **Microsoft 365** (`Business Basic` / `Nonprofit`) | • מסחרי: **\$6/משתמש** (שנתי, ~20 ₪); `Standard`: \$12.50<br>• עמותות: **\$0** עד 300 משתמשים ב־Basic; `Standard` ב־\$3.50; `Premium` ב־\$5.50 | • 1 TB OneDrive/SharePoint כבר ב־Basic.<br>• תואם לתשתית של רוב המועצות האזוריות בישראל.<br>• כולל CDPA של מיקרוסופט. | מחייב פיתוח מתאם `GraphAPIAdapter` (SharePoint/OneDrive + Exchange) במקום Google Drive/Gmail. |
| **Zoho Workplace / Zoho Mail** | • דוא"ל בלבד (`Mail Lite`): **\$1–\$1.25/משתמש** (~3.5–4 ₪)<br>• חבילה מלאה (`Standard`): **\$3/משתמש** (~10 ₪) | • חיסכון של **55%–85%** מול גוגל.<br>• כולל דאטה־סנטר אירופי (EU) ו־GDPR DPA. | ממשק ניהול מורכב יותר, פחות מוכר למתנדבים בארץ, ודורש מתאם API/IMAP ייעודי. |
| **Nextcloud מנוהל באירופה** (למשל *Hetzner Storage Share*) + שרת מייל רזה | • אחסון: **~€4.29/חודש (~17 ₪) ל־1 TB** ללא הגבלת משתמשים<br>• דוא"ל נפרד (Amazon SES / IMAP): **~3–15 ₪/חודש לכל הדומיין** | • **תמחור לפי נפח ולא פר־משתמש:** 25 משתמשים בפחות מ־35 ₪/חודש.<br>• שרתים בגרמניה/פינלנד (**EEA** — תואם תקנות העברת מידע לחו"ל 2001). | אין שרת דוא"ל מובנה ואין Google Docs; דורש מתאם WebDAV/SMTP ב־Proto-cool. |

### 6.2 חלופות ל־Gemini API (AI ו־Embeddings)

| שירות אלטרנטיבי | עלות ורמת ציות | מתי כדאי? |
| :--- | :--- | :--- |
| **Google Vertex AI — EU (`aiplatform.eu.rep.googleapis.com`) או תל אביב (`me-west1`)** | תעריפים דומים (תוספת ~10% בחלק מהמודלים באזורים לא־גלובליים), עם **GCP CDPA** והגבלת מיקום עיבוד (Data Residency). | **שדרוג הציות המומלץ ביותר:** שומר על אותו SDK של גוגל, אך מונע עיבוד בארה"ב ומחזק את העמידה בתקנות העברת מידע לחו"ל (2001). *(יש לוודא זמינות מודלים עדכניים ב־`me-west1` לעומת `eu`).* |
| **Azure AI Foundry — Data Zone EU** (מודלי OpenAI) | עיבוד ואחסון בגבול הנתונים של האיחוד האירופי (EEA) תחת DPA של מיקרוסופט וללא אימון (~20% פרמיה על Global בחלק מהמודלים). | הבחירה הטבעית אם הוועד פועל על Microsoft 365 של המועצה האזורית. |
| **Mistral AI API (צרפת — EEA)** | מודלים חסכוניים בעיבוד אירופי (למשל `Mistral Small` ב־**\$0.10–\$0.14** למיליון טוקנים) תחת GDPR. | מתאים למשימות סיווג וסינון זולות באירופה; בעברית מוניציפלית מורכבת איכות הפלט לרוב נמוכה יותר מג'מיני. |
| **OpenAI Developer API** (`GPT-4o mini`) | **\$0.15 קלט / \$0.60 פלט** למיליון טוקנים (כולל DPA ב־API, ללא אימון). | חלופה זולה למשימות קלות, אך שרתיה בארה"ב (אותה רגישות משפטית של AI Studio). |

### 6.3 חלופות לשירותים משלימים

- **תמלול אודיו (`BL-07`):** **ivrit.ai** (קוד פתוח ישראלי מותאם לעברית עם זיהוי דוברים — **0 ₪** בהרצה מקומית או עלות GPU זניחה בענן) או **Soniox EU** (**\$0.12 לשעת תמלול** בעיבוד אירופי עם DPA), במקום מנוי של 79–299 ₪/חודש.
- **דיוור OTP והתראות מערכת:** **Amazon SES** בעלות של **~\$0.10 ל־1,000 מיילים** (פחות מ־1 ₪ לחודש לוועד) אם מפרידים את המייל היוצא מ־Google Workspace.
- **גיבוי ארכיון בלתי תלוי:** **Hetzner Storage Box** (אירופה) או **GCP Cloud Storage Archive** בעלות של שקלים בודדים לחודש ל־1 TB מוצפן, במקום כלי גיבוי SaaS ב־\$2–\$4 למשתמש.
- **הפרדה ממערכות ERP/גבייה יישוביות:** אין להחליף או לשלם כפול על תכונות הנה"ח אם היישוב כבר מפעיל **Topic**, **קמפלוס**, **ESHUV** או **תקציבית** — מספיק לייצא מהן דוחות CSV/PDF לארכיון המערכת.

### 6.4 תמצית: שלוש תצורות מומלצות לבחירה

1. **מקסימום חיסכון וציות לוועד מקומי:** תיבות תחת **המועצה האזורית** (0 ₪) + מפתח **Vertex AI EU / Gemini Paid Tier** ב־Batch + Model Tiering (**~10–40 ₪/חודש**).
2. **עצמאות ממועצה בתקציב רזה (תואם 100% לקוד Proto-cool הקיים):** **2–3 רשיונות `Google Workspace Business Starter`** + Google Groups + Cloud Identity Free/OTP + דומיין `.org.il` + **Gemini Paid Tier** (**~60–85 ₪/חודש**).
3. **ריבונות אירופית ומחיר שטוח לעשרות מתנדבים (הרחבה עתידית של המוצר):** מתאם ל־**Nextcloud באירופה (Hetzner)** + **Amazon SES** + **Vertex AI EU / Mistral** (**~30–60 ₪/חודש ל־20+ משתמשים יחד**).

---

## 7. מקורות ואסמכתאות

### Google Workspace, זהויות, פרטיות ו־Gemini
- [השוואת תוכניות ותמחור Google Workspace (עברית)](https://workspace.google.com/pricing?hl=he)
- [Compare Business editions — Google Workspace Help](https://knowledge.workspace.google.com/admin/getting-started/editions/compare-business-editions)
- [Compare Flexible and Annual/Fixed-Term payment plans — Google Workspace Help](https://knowledge.workspace.google.com/admin/billing/compare-flexible-and-annual-fixed-term-payment-plans)
- [Manage shared drives as an admin — Google Workspace Help](https://knowledge.workspace.google.com/admin/drive/manage-shared-drives-as-an-admin)
- [Google Vault Overview — Google Workspace Help](https://knowledge.workspace.google.com/vault/getting-started/vault-overview)
- [Data retention and lag times (6-month audit logs) — Google Workspace Help](https://knowledge.workspace.google.com/admin/reports/data-retention-and-lag-times)
- [Google Workspace for Nonprofits](https://www.google.com/nonprofits/offerings/workspace/) · [Nonprofits Eligibility Guidelines (Israel)](https://support.google.com/nonprofits/answer/3215869?hl=en&co=GENIE.CountryCode%3DIL)
- [Cloud Identity Editions (Free up to 50 users) — Google Cloud](https://docs.cloud.google.com/identity/docs/editions)
- [Cloud Data Processing Addendum (CDPA) — Google Cloud](https://cloud.google.com/terms/data-processing-addendum)
- [Gemini Developer API Pricing — Google AI Studio](https://aistudio.google.com/docs/pricing)
- [Gemini API Models — Google AI Studio](https://aistudio.google.com/docs/models)
- [Gemini API Additional Terms of Service — Google AI Studio](https://aistudio.google.com/docs/terms)
- [Gemini API Pricing Breakdown (Dec 2026) — Bearly](https://bearly.ai/guides/gemini-api-pricing) · [Gemini API & Embedding 2 Pricing (2026) — Maximem](https://www.maximem.ai/blog/gemini-api-pricing-2026)

### דומיין ישראלי ושער מטבע
- [איגוד האינטרנט הישראלי (ISOC-IL)](https://www.isoc.org.il/)
- [מחירי דומיינים ישראליים (`.co.il` / `.org.il`, דצמבר 2026) — דניאל זריהן](https://danielzrihen.co.il/domain-price/)
- [שערי חליפין — בנק ישראל](https://www.boi.org.il/en/economic-roles/financial-markets/exchange-rates/) · [USD to ILS — Xe](https://www.xe.com/currencyconverter/convert/?Amount=1&From=USD&To=ILS)

### שירותים אלטרנטיביים (ענן, AI, תמלול וגיבוי)
- [Microsoft 365 Business Plans and Pricing](https://www.microsoft.com/en/microsoft-365/business/microsoft-365-plans-and-pricing) · [Microsoft 365 Plans for Nonprofits](https://www.microsoft.com/en-us/microsoft-365/business/nonprofit-plans-and-pricing) · [Microsoft 365 for Nonprofits (2026) — Flamingo](https://www.flamingo.run/blog/microsoft-365-for-nonprofits)
- [Google Workspace Alternatives for Business Email (2026) — Mailtrap](https://mailtrap.io/blog/google-workspace-alternatives/) · [Google Workspace vs Zoho Workplace (2026) — HelpCompare](https://helpcompare.com/google-workspace-vs-zoho-workplace/)
- [Hetzner Storage Share (Managed Nextcloud, EU)](https://www.hetzner.com/storage/storage-share/) · [Hetzner Storage Box](https://www.hetzner.com/storage/storage-box/) · [Nextcloud Hub vs Hetzner Storage Share — MassiveGRID](https://massivegrid.com/nextcloud-vs-hetzner-storage-share/)
- [Google Vertex AI Overview (`me-west1` & EU, 2026) — Hokai](https://hokai.io/hub/services/google-vertex-ai)
- [GDPR Compliant AI & Voice AI: EU-Hosted Providers (Vertex AI EU, Azure Data Zone EU, Soniox EU, Nov 2026) — Micdrop](https://micdrop.dev/blog/eu-hosted-voice-ai-providers-gdpr)
- [Mistral AI API Pricing Guide (2026) — APIpulse](https://www.getapipulse.com/mistral.html) · [OpenAI GPT-4o mini Pricing — AI Pricing Guru](https://www.aipricing.guru/models/gpt-4o-mini/)
- [ivrit.ai Hebrew Transcription Architecture (GitHub)](https://github.com/ivrit-ai/transcribe-service/blob/master/ARCHITECTURE.md)
