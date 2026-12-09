# WriteBand - পূর্ণাঙ্গ Project Report

**নথির উদ্দেশ্য:** এই ফাইলটি প্রথমবার প্রজেক্ট দেখার পর বুঝতে সাহায্য করে WriteBand-এ কোন feature আছে, প্রতিটি feature কীভাবে কাজ করে, কোন URL ব্যবহার করে এবং কোন database model ও external service জড়িত।

## 1. Project পরিচিতি

WriteBand একটি Django-ভিত্তিক IELTS Writing Practice এবং learning platform।

- Framework: Django 5.2
- Database: SQLite (`db.sqlite3`)
- Frontend: Django templates, HTML, CSS এবং ছোট JavaScript
- AI evaluation: Gemini, OpenRouter এবং Groq fallback
- AI tutor: Gemini, OpenRouter এবং Groq fallback
- Email: local console backend, SMTP বা Brevo HTTPS API backend
- মূল ভৌগোলিক বিভাগ:
  - Account registration ও password reset
  - Writing prompt practice
  - Full 60-minute Writing exam
  - Multi-provider IELTS evaluation
  - Multi-provider AI tutor
  - Student dashboard এবং analytics
  - Daily challenge, streak এবং achievements
  - Vocabulary এবং Bengali-English dictionary
  - Grammar practice এবং test
  - Weakness-based practice
  - Public homepage এবং customizable site settings

## 2. Technology ও configuration

মূল packages:

- `Django>=5.2,<6.0`
- `Pillow>=11.3,<13.0`
- `python-dotenv>=1.0,<2.0`

মূল configuration ফাইল:

- [config/settings.py](/D:/Urmi Mam Report/WriteBand/config/settings.py) - Django settings, database, static/media, email এবং AI keys
- [config/urls.py](/D:/Urmi Mam Report/WriteBand/config/urls.py) - top-level URL routing
- [.env.example](/D:/Urmi Mam Report/WriteBand/.env.example) - environment variable template
- [requirements.txt](/D:/Urmi Mam Report/WriteBand/requirements.txt) - Python dependencies
- [db.sqlite3](/D:/Urmi Mam Report/WriteBand/db.sqlite3) - SQLite database

Runtime `.env`-এ সংরক্ষিত variable-এর নামগুলো:

- `DJANGO_SECRET_KEY`
- `DJANGO_DEBUG`
- `DJANGO_ALLOWED_HOSTS`
- `DJANGO_CSRF_TRUSTED_ORIGINS`
- `DJANGO_EMAIL_BACKEND`
- `BREVO_API_KEY`
- `DJANGO_EMAIL_HOST`
- `DJANGO_EMAIL_PORT`
- `DJANGO_EMAIL_USE_TLS`
- `DJANGO_EMAIL_HOST_USER`
- `DJANGO_EMAIL_HOST_PASSWORD`
- `DJANGO_DEFAULT_FROM_EMAIL`
- `GEMINI_API_KEY`
- `GEMINI_MODEL`
- `GROQ_API_KEY`
- `GROQ_MODEL`
- `OPENROUTER_API_KEY`
- `OPENROUTER_MODEL`

> `.env`-এ API key বা password কখনও source code বা chat message-এ রাখা উচিত নয়।

## 3. Project structure

প্রজেক্টটি Django app অনুযায়ী ভাগ করা:

| App | দায়িত্ব |
| --- | --- |
| `accounts` | Registration, login, profile, password reset এবং legacy verification |
| `practice` | Writing prompts, saved responses, model answers এবং full exam |
| `evaluation` | Gemini/OpenRouter/Groq IELTS evaluation fallback ও evaluation report |
| `chatbot` | Gemini/OpenRouter/Groq AI tutor fallback |
| `dashboard` | Student analytics, history এবং study goal |
| `learning` | Vocabulary, dictionary, grammar, daily challenge, streak ও weakness practice |
| `siteconfig` | Homepage, branding, announcement ও support email |
| `reading` | Admin-managed Academic/General Training Reading practice, full tests ও results |

Server-rendered templateগুলো [templates/](/D:/Urmi Mam Report/WriteBand/templates/) এবং app-specific account templateগুলো প্রতিটি app-এর `templates/` folder-এ আছে।

## 4. Public homepage ও navigation

Homepage URL:

- `/` - public homepage

Homepage সকল feature-এর preview দেখায়। তবে practice, evaluation, tutor, dashboard এবং learning-এর লেখা, saving ও history অংশগুলো account ছাড়া দেখা বা ব্যবহার করা যায় না।

### Public দিক

- Homepage-এর heading, eyebrow, highlight, tagline এবং footer text `SiteSettings` model থেকে আসে।
- Optional announcement এবং support emailও admin থেকে সেট করা যায়।
- `/accounts/login/` এবং `/accounts/register/` থেকে account flow শুরু হয়।

## 5. Account ও authentication

মূল URLগুলো [accounts/urls.py](/D:/Urmi Mam Report/WriteBand/accounts/urls.py)-তে আছে।

| Feature | URL | কাজ |
| --- | --- | --- |
| Account index | `/accounts/` | login হলে dashboard-এ, না হলে login-এ redirect |
| Login | `/accounts/login/` | username অথবা email দিয়ে login |
| Logout | `/accounts/logout/` | session থেকে logout |
| Register | `/accounts/register/` | active account তৈরি করে সঙ্গে সঙ্গে login |
| Profile | `/accounts/profile/` | account data এবং profile details edit |
| Password change | `/accounts/password-change/` | login থাকা অবস্থায় password change |
| Password reset request | `/accounts/password-reset/` | email দিয়ে reset code পাঠানো |
| Reset verification | `/accounts/password-reset/verify/` | reset code ও নতুন password verify |

### Registration flow

1. User username, email এবং password দেয়।
2. `RegistrationForm` email duplicate আছে কি না পরীক্ষা করে।
3. Django `User` active অবস্থায় তৈরি হয়; email code পাঠানো হয় না।
4. User সঙ্গে সঙ্গে login হয়ে dashboard-এ যায়।

নতুন account-এর জন্য verification code লাগে না। আগের release-এ pending থাকা account password-reset code যাচাই করে password reset করার সময় active হয়।

### Login

Login field-এর নাম `Username or email`, তাই user username বা email দুটোই ব্যবহার করতে পারে। প্রতিবার successful login-এর পর account email-এ logo, dashboard link এবং account-security reminder-সহ branded HTML email পাঠানো হয়। Email delivery ব্যর্থ হলেও login বন্ধ হয় না; failure server log-এ লেখা হয়।

### Password reset

1. Email দেওয়া হলে eligible account থাকলে reset OTP পাঠানো হয়।
2. OTP hashed এবং 10 মিনিট valid রাখা হয়।
3. Email + OTP + নতুন password যাচাই করা হয়।
4. Password পরিবর্তন হলে reset এবং পুরোনো email-verification record মুছে যেতে পারে।
5. Password validator অনুযায়ী দুর্বল password reject করা হয়।

## IELTS Reading module

Reading dashboard: `/reading/`; সাধারণ history-তে Reading attempts-ও দেখা যায়।

- Reading আলাদা Django app; Writing models বা routes পরিবর্তন করে না।
- Staff `/admin/` থেকে Academic বা General Training practice/full tests, passages/sections, 14 ধরনের প্রশ্ন, answer options, accepted answers এবং explanations পরিচালনা করতে পারে।
- Full test publish করতে ঠিক 3টি numbered passage/section, ধারাবাহিক Q1–Q40, এবং 60 মিনিট আবশ্যক। Admin preview-তে answer key দেখানো হয় না।
- Student full test, passage/section practice অথবা question-type practice শুরু করতে পারে। Answers attempt snapshot-এ autosave হয়, অন্য user-এর attempts/results 404 দেয়, এবং key/explanation submission-এর আগে response-এ থাকে না।
- Result-এ correct/incorrect/unanswered, passage/type breakdown, accepted answers ও explanations থাকে। Partial practice-এর জন্য full-test band দেখানো হয় না।
- `/reading/vocabulary/`-এ save করা সব Reading word নিয়ে personal vocabulary exam দেওয়া যায়; চার বা তার বেশি word থাকলে multiple choice, কম থাকলে typed answers নেয় এবং শেষে score/review দেখায়।
- Academic ও General Training raw-score ranges `Reading band conversions` Admin section-এ আলাদা এবং editable; bundled values কেবল approximate starter configuration, official IELTS conversion নয়।
- Migration-এ original Academic ও General Training starter practice set আছে; প্রত্যেকটিতে 3টি passage/section এবং 14টি supported question type-এর একটি করে প্রশ্ন। পাশাপাশি 12টি focused familiar-topic practice set আছে, যেমন The Thirsty Crow ও Liar Shipyard; প্রতিটিতে original passage এবং 10টি প্রশ্ন। এগুলো full mock নয়; 40-question test staff-কে admin থেকে তৈরি ও publish করতে হবে।
- Reading CSS template source এক জায়গায় রাখা হয়েছে এবং Reading route-এ shared base template থেকে `<style>` block হিসেবে inline হয়; অন্য page-এ এই CSS যোগ হয় না।
- Reading schema migration প্রয়োগ করতে `python manage.py migrate` চালাতে হবে।

### Profile

Profile-এ Django `User`-এর username, first name, last name এবং email edit করা যায়।
অতিরিক্ত [UserProfile](/D:/Urmi Mam Report/WriteBand/accounts/models.py)-এ থাকে:

- bio
- phone
- location
- target IELTS band
- profile picture

Email পরিবর্তন করলে নতুন address-এর verification চাওয়া হয় না; account login অবস্থায় থাকে।

## 6. Writing practice

Route: `/practice/`

মূল prompt categories:

### Academic Writing Task 1

- Line Graph
- Bar Chart
- Pie Chart
- Table
- Map
- Process Diagram

### General Training Task 1

- Formal Letter
- Semi-formal Letter
- Informal Letter

### Writing Task 2

- Opinion Essay
- Discussion Essay
- Advantages and Disadvantages
- Problem and Solution
- Two-part Question

প্রতিটি [WritingPrompt](/D:/Urmi Mam Report/WriteBand/practice/models.py)-এ আছে:

- unique slug
- category
- title
- prompt text
- supporting information
- matching built-in chart/table/map/process visual for each Academic Task 1 starter prompt
- optional uploaded question image, which overrides the built-in visual
- image alt text
- model answer
- vocabulary explanations
- sentence structures
- time limit
- active/inactive state

### Prompt detail flow

URL: `/practice/<slug>/`

1. Login করা student active prompt খুলে।
2. Page task type অনুযায়ী minimum word target দেখায়।
3. Word counter এবং browser-side draft/autosave JavaScript ব্যবহার হয়।
4. Save করলে `WritingResponse`-এ একই user + prompt-এর জন্য একমাত্র draft/update হয়।
5. response_text খালি না হলে `WritingPracticeSubmission`-এ submitted snapshot তৈরি হয়।
6. একই save action study activity হিসেবেও গোনা হয়।

এক user এক prompt-এর জন্য একমাত্র draft রাখতে পারে। তবে submission historyে প্রতিটি non-empty save আলাদাভাবে রাখা হতে পারে।

Academic Task 1-এর line graph, bar chart, pie chart, table, map ও process prompt-এ supporting তথ্যের সঙ্গে মিলে এমন visual দেখানো হয়। General Training letter এবং Task 2 essay prompt-এ অপ্রাসঙ্গিক chart দেখানো হয় না।

### Model answer

URL: `/practice/<slug>/model-answer/`

- Original Band 9-style sample response
- Vocabulary explanation
- Useful sentence structures
- Save to favorites link

এগুলো study example; official IELTS score বা guaranteed result না।

## 7. Full IELTS Writing exam

Route:

- `/practice/exam/`
- `/practice/exam/start/`
- `/practice/exam/<pk>/`
- `/practice/exam/<pk>/autosave/`
- `/practice/exam/<pk>/submit/`
- `/practice/exam/history/`
- `/practice/exam/attempts/<pk>/`

### Exam start

1. Active prompt থেকে random Task 1 prompt বেছে নেয়।
2. Active prompt থেকে random Task 2 prompt বেছে নেয়।
3. `WritingExamAttempt` তৈরি হয়।
4. Shared 60-minute countdown শুরু হয়।

### Exam behavior

- Task 1 এবং Task 2-এর আলাদা live word count
- browser draft autosave
- server-side autosave endpoint
- manual confirmation এবং submit
- timeout হলে automatic submit
- submitted_at এবং auto_submitted status সংরক্ষণ
- submitted exam-এর response এবং prompt history review পেজে দেখা যায়

Deadline calculation হলো `started_at + 60 minutes`।

## 8. AI IELTS writing evaluation

URL: `/evaluation/`

তৈরি ফাংশন: [evaluation/ai_service.py](/D:/Urmi Mam Report/WriteBand/evaluation/ai_service.py)

### Evaluation flow

1. Student prompt এবং response লিখে submit করে।
2. Server configured provider-গুলো নির্ধারিত order-এ চেষ্টা করে: Gemini, OpenRouter, তারপর Groq।
3. Prompt, category, supporting information এবং student response বর্তমান provider-কে পাঠানো হয়।
4. Provider structured JSON response দেয়।
5. Response-এর band এবং required fields validate/normalize করা হয়; provider failure বা invalid response হলে পরের provider চেষ্টা হয়।
6. চারটি criterion-এর average থেকে overall estimated band নির্ণয় হয়।
7. কোনো provider valid response দিলে `WritingEvaluation` database-এ সংরক্ষিত হয়।
8. evaluation report current tutor context হিসেবে session-এ রাখা হয়।

AI provider settings:

- `GEMINI_API_KEY`
- `GEMINI_MODEL`
- `OPENROUTER_API_KEY`
- `OPENROUTER_MODEL`
- `GROQ_API_KEY`
- `GROQ_MODEL`

### Evaluated criteria

- Task Achievement / Task Response
- Coherence and Cohesion
- Lexical Resource
- Grammatical Range and Accuracy

Report-এ থাকতে পারে:

- four criterion band
- criterion feedback
- grammar mistakes
- vocabulary improvements
- sentence corrections
- paragraph improvements
- off-topic assessment
- strengths
- weaknesses
- improvement suggestions
- overall estimated band

Scoring rule:

- চার criterion-এর mean
- দুই দিয়ে গুণ করে nearest 0.5 band round
- valid band 0 থেকে 9 এবং .5 increments

> Overall band AI estimate; official IELTS result নয়।

### Privacy ও storage

`WritingEvaluation` model report এবং overall band রাখে। পূর্ণ essay report model-এ আলাদা করে save করা হয় না।
তবে report-এর quoted examples/feedback এবং evaluation session context student_response temporary session context হিসেবে থাকতে পারে।

## 9. AI tutor / chatbot

Route: `/chatbot/` এবং `/chatbot/widget/`

Chat service [chatbot/ai_tutor.py](/D:/Urmi Mam Report/WriteBand/chatbot/ai_tutor.py) Gemini, OpenRouter এবং Groq API fallback হিসেবে ব্যবহার করে।

### Provider priority

প্রথম configured provider অনুযায়ী চেষ্টা হয়:

1. Gemini
2. OpenRouter
3. Groq

Provider fail করলে বা evaluation-এর জন্য invalid response দিলে পরের configured provider চেষ্টা করা হয়। প্রথম provider সফল হলে পরের provider-গুলো আর call হয় না।

### Tutor context

Tutor চালু হলে ব্যবহার হতে পারে:

- বর্তমানে selected prompt
- prompt text
- supporting information
- student-এর saved response
- latest evaluation report
- model answer
- recent chat history

Context আসে:

- evaluation page থেকে সফল report submit হলে
- practice/model answer page থেকে `?prompt=<slug>` হলে
- session-এ আগে সংরক্ষিত context থেকে

Conversation database-এ রাখা হয় না। Django session-এ সর্বোচ্চ 8 exchange রাখা হয়। Clear action ইতিহাস মুছে দেয়।

Tutor infer করে প্রশ্নটি:

- grammar correction
- vocabulary
- task response
- model answer explanation
- general IELTS advice

উত্তরটি সাধারণত clear Bengali explanation এবং English corrected/examples হিসেবে আসে।

## 10. Student dashboard

URL:

- `/dashboard/`
- `/dashboard/history/`

Dashboard শুধু successful AI evaluations ব্যবহার করে; timed exam attempts নয়।

### Dashboard summary

- total AI evaluations
- average band
- highest band
- Task 1 average
- Task 2 average
- recent evaluations
- progress chart
- weakest criteria
- common weaknesses
- improvement suggestions
- period comparison

Time filter:

- 7 দিন
- 30 দিন
- সব সময়

Period filter selected হলে preceding period-এর average-এর সাথে তুলনা করা হয়।

### Learning summary

Dashboard-এ দেখা যায়:

- today-এর study goal
- today-এর completed activities
- current streak
- best streak
- daily challenge status
- favorite count
- saved vocabulary count
- grammar attempt count
- grammar accuracy
- achievements

### History

History page-এ:

- writing practice submission history
- full exam attempts
- AI evaluation history
- current session-এর tutor conversation

## 11. Advanced learning tools

Route: `/learning/`

### Daily writing challenge

URL: `/learning/daily-challenge/`

- প্রতিদিন একটি prompt rotationally বেছে নেয়।
- Saving হলে `DailyChallengeCompletion` তৈরি হয়।
- প্রতিটি user প্রতিদিন একবার completion record রাখতে পারে।
- completion করলে CHALLENGE study activity গোনা হয়।

### Daily goal

- প্রতি ইউজারের প্রতিদিনের target 1-10 activity.
- writing, evaluation, grammar, challenge, exam এবং vocabulary activity target হিসেবেও গোনা হয়।
- elapsed minutes নয়, completed activity countই goal progress।

### Streak ও achievements

Streak calculation study activity-এর distinct dates থেকে হয়।

Badges:

- First evaluation
- Five evaluations
- First daily challenge
- Seven-day streak
- Ten vocabulary entries
- Ten grammar exercises
- Ten favorite questions
- Seven study days

Badge earning [learning/services.py](/D:/Urmi Mam Report/WriteBand/learning/services.py)-এর `award_achievements()` দিয়ে update হয়।

## 12. Vocabulary builder

### Personal vocabulary

URL: `/learning/vocabulary/`

- word
- meaning
- example
- learned/unlearned status
- source prompt

এক user একই word একাধিকবার save করতে পারে না।

### Vocabulary practice

URL: `/learning/vocabulary/practice/`

- English-to-Bengali
- Bengali-to-English
- random easy dictionary entry
- answer করলে correct/incorrect feedback
- incorrect হলে expected translation দেখায়
- practice activity একটি study activity হিসেবে গোনা হয়

Answer matching:

- punctuation, case এবং whitespace normalize
- listed alternative translation accepted
- একটি spelling edit accepted যদি word অন্তত 5 character হয়
- ambiguous near-match হলে অন্য exact dictionary entry conflict পরীক্ষা হয়

### Vocabulary test

URL: `/learning/vocabulary/test/`

- 1-100 question
- single direction বা mixed direction
- available easy words-এর মধ্যে sample
- শেষে score ও review
- completed test একটি study activity হিসেবে গোনা হয়

Test state temporary Django session-এ থাকে।

## 13. Dictionary

URL: `/learning/dictionary/`

দুটি bundled dataset ব্যবহার করে:

- BengaliDictionary
- ProjectShobdo

Dictionary entry-তে থাকতে পারে:

- English word
- Bengali meaning
- pronunciation
- part of speech
- definitions
- examples
- etymology source
- etymology derivation

Search English, Bengali অথবা definitions-এর মধ্যে চালানো যায়। পেজ প্রতি 50 entry।

Data load command:

```powershell
python manage.py import_bengali_dictionary
python manage.py import_shobdo_dictionary
```

Data license ও attribution repository-এর মধ্যে data folder-এ রাখা আছে।

## 14. Grammar learning

### Grammar library

URL: `/learning/grammar/rules/`

- topic-wise rules
- explanation
- example
- common mistake

### Quick grammar drill

URL: `/learning/grammar/`

- random active grammar question
- 2-6 answer options
- submit করলে correct/incorrect এবং explanation
- attempt `GrammarAttempt`-এ সংরক্ষিত
- activity record করা হয়

### Grammar test

URL: `/learning/grammar/test/`

- এক বা একাধিক grammar topic নির্বাচন
- test length
- available questions-এর মধ্যে random selection
- session-এ quiz progress
- শেষে score ও answer/explanation review
- completed test একটি study activity হিসেবে গোনা হয়

## 15. Favorites

URL: `/learning/favorites/`

Student prompt detail page থেকে prompt favorite করতে পারে।
এক user + prompt pair শুধু একবার থাকতে পারে।

### Weakness-based practice

URL: `/learning/weakness-practice/`

- সব AI evaluation report-এর criterion average দেখে weakest criterion বেছে নেয়।
- Task 1 ও Task 2 average দেখে weak task বেছে নেয়।
- weakest criterion অনুযায়ী relevant tool suggest করে।
- Grammatical weakness হলে grammar practice
- Lexical weakness হলে vocabulary builder
- উপযুক্ত promptগুলোর shortlist দেখায়।

## 16. Django models

Database schema-র মূল models:

| Model | মূল তথ্য |
| --- | --- |
| Django `User` | username, email, password, active/staff status |
| `EmailVerificationCode` | পুরোনো signup verification record; নতুন registration-এ আর তৈরি হয় না |
| `PasswordResetCode` | hashed reset OTP, expiry, attempts |
| `UserProfile` | bio, phone, location, target band, picture |
| `WritingPrompt` | IELTS prompt, category, image, model answer, vocabulary এবং structures |
| `WritingResponse` | user-এর প্রতি prompt-এর saved draft |
| `WritingPracticeSubmission` | history snapshot |
| `WritingExamAttempt` | 60-minute exam prompts, responses এবং submit state |
| `WritingEvaluation` | overall band এবং JSON AI report |
| `FavoriteQuestion` | user-এর favorite prompts |
| `VocabularyEntry` | saved personal vocabulary |
| `BengaliDictionaryEntry` | English-Bengali dictionary data |
| `GrammarTopic` | grammar topic |
| `GrammarRule` | topic-wise rule এবং examples |
| `GrammarQuestion` | multiple-choice grammar question |
| `GrammarAttempt` | grammar answer history |
| `DailyChallengeCompletion` | daily challenge complete status |
| `StudyActivity` | activity type এবং date |
| `DailyStudyGoal` | daily target activity |
| `UserAchievement` | earned badge |
| `SiteSettings` | public branding ও homepage content |

Chat session এবং chat messages database model হিসাবে সংরক্ষিত নয়; Django session-এ temporary থাকে।

## 17. URL map সংক্ষেপ

| Prefix | App |
| --- | --- |
| `/` | Public homepage |
| `/admin/` | Django admin |
| `/accounts/` | Authentication and profile |
| `/practice/` | Prompt practice ও exam |
| `/evaluation/` | AI writing evaluation |
| `/chatbot/` | AI tutor |
| `/dashboard/` | Student analytics |
| `/learning/` | Vocabulary, dictionary, grammar ও challenge |

## 18. Django admin

Staff `/admin/` থেকে manage করতে পারে:

- users এবং account active/status data
- writing prompts
- prompt images এবং image alt text
- model answers
- vocabulary এবং sentence structures
- saved responses
- practice submissions
- exam attempts
- AI evaluation reports
- grammar topics, rules এবং questions
- favorite/vocabulary/attempt/activity/achievement records
- site name, homepage text, announcement এবং support email

User/student-generated response এবং attempt admin view-গুলো সাধারণত read-only।

## 19. External integrations

### Google Gemini

- AI writing evaluation ও AI tutor fallback
- structured JSON response
- API key `.env`-এ
- HTTP 401/403, 429, 503 এবং timeout-এর friendly error handling

### OpenRouter এবং Groq

- AI writing evaluation ও AI tutor fallback
- OpenAI-compatible chat completion API
- provider fallback
- 90-second timeout
- API key `.env`-এ

### Email delivery

Console:

- development-এর জন্য password-reset email console-এ print

SMTP:

- Gmail বা অন্য SMTP server

Brevo API:

- PythonAnywhere Free-এর মতো restricted network-এর জন্য HTTPS API backend

## 20. Local setup

```powershell
cd "D:\Urmi Mam Report\WriteBand"

python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1

pip install -r requirements.txt
Copy-Item .env.example .env
```

`.env`-এ private secret এবং API keys বসান।

```powershell
python manage.py migrate
python manage.py import_bengali_dictionary
python manage.py import_shobdo_dictionary
python manage.py runserver
```

Browser:

- `http://127.0.0.1:8000/`
- admin: `http://127.0.0.1:8000/admin/`

## 21. Request/feature flow সারাংশ

### Writing evaluation

```text
Practice page
  -> saved WritingResponse
  -> Evaluation form
  -> Gemini attempt
  -> fail/invalid হলে OpenRouter attempt
  -> fail/invalid হলে Groq attempt
  -> JSON report normalize
  -> WritingEvaluation database
  -> dashboard analytics
  -> session tutor context
```

### AI tutor

```text
Prompt / model answer / evaluation page
  -> session tutor_context
  -> user question
  -> recent session history
  -> Gemini attempt
  -> fail হলে OpenRouter attempt
  -> fail হলে Groq attempt
  -> answer
  -> session tutor_messages
```

### Exam

```text
Exam start
  -> random Task 1 prompt
  -> random Task 2 prompt
  -> 60-minute attempt
  -> browser/server autosave
  -> manual submit অথবা deadline
  -> exam history/detail
  -> study activity
```

### Learning activity

```text
writing / evaluation / grammar / vocabulary / exam / challenge
  -> StudyActivity
  -> streak calculation
  -> daily goal progress
  -> achievement eligibility
  -> dashboard/learning summary
```

## 22. Important implementation limitations

- Database SQLite; heavy concurrent production workload-এর জন্য উপযুক্ত না হতে পারে।
- Settings-এ [DEBUG = False](/D:/Urmi Mam Report/WriteBand/config/settings.py) hardcoded আছে। `.env`-এর `DJANGO_DEBUG` এখানে ব্যবহার হচ্ছে না।
- Media files Django static dev behavior-এর বাইরে deployment server setup প্রয়োজন।
- AI evaluation chart/image বাস্তবে image vision না করে prompt text/supporting information পড়ে।
- AI scores official IELTS result নয়।
- AI tutor conversation database-এ permanent নয়।
- Evaluation history full response save করে না।
- Practice submission এবং saved draft আলাদা model।
- Dashboard-এর evaluation history old evaluations backfill করে না।
- External provider availability, quota এবং pricing API provider-এর ওপর নির্ভরশীল।

## 23. Testing ও verification

প্রজেক্টে Django test modules আছে:

- `accounts/tests.py`
- `practice/tests.py`
- `evaluation/tests.py`
- `chatbot/tests.py`
- `dashboard/tests.py`
- `learning/tests.py`
- `siteconfig/tests.py`

সম্পূর্ণ test suite চালাতে:

```powershell
python manage.py test
```

নির্দিষ্ট app test চালাতে:

```powershell
python manage.py test accounts
python manage.py test practice
python manage.py test evaluation
python manage.py test chatbot
python manage.py test dashboard
python manage.py test learning
python manage.py test siteconfig
```
