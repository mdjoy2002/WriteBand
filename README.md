# WriteBand

WriteBand is a Django IELTS preparation app with IELTS Writing practice and an admin-managed IELTS Reading module. Its public homepage previews the available features; using practice, model answers, AI evaluation, the AI tutor, dashboard, and study tools requires an account and login. Registration activates the account immediately without email verification. The app includes login with either username or email, a branded email after each successful login, logout, OTP-based password reset, profile editing, and password change. Password-reset codes expire after 10 minutes; resetting a password also activates a legacy pending signup. The Writing practice library has 14 starter prompts across Academic Task 1, General Training Task 1, and Writing Task 2, with a timer, word counter, browser draft autosave, account-based response saving, and optional question-image uploads. Signed-in students can request AI IELTS writing feedback and discuss their current prompt, response, report, or model answer with the AI tutor.

## IELTS Reading module

The login-protected Reading dashboard is at `/reading/`. Two original Academic and General Training starter practice sets are included; each has three passages/sections and one question for each of the 14 supported formats. Twelve additional short practice sets cover familiar topics such as **The Thirsty Crow**, **Liar Shipyard**, classic fables, a lighthouse and bees. Each familiar-topic passage now has 10 questions for longer passage practice. Their passages are original retellings or explanations, not copied IELTS passages. Staff can create or edit practice and full tests in Django Admin, add passages/sections and numbered questions, add answer options and accepted answers, preview a test, and publish it when complete. A full test must have three passages/sections, 40 consecutively numbered questions, and a 60-minute duration; starter sets are practice material, not full mocks.

Fourteen question formats are supported, including multiple choice, True/False/Not Given, Yes/No/Not Given, matching, completion, diagram labels, and short answers. Student attempts autosave, can be resumed, and are private to their owner. Answers and explanations are only shown after submission. Full-test score conversions for Academic and General Training are stored as editable approximate band ranges under **Reading band conversions** in Django Admin; partial practice sessions show raw counts rather than misleading full-test bands. Results include passage/type breakdowns, answer review, history, and Reading dashboard statistics. Apply database changes using `python manage.py migrate`.

## Run locally

1. Create and activate a virtual environment:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. Install dependencies and configure environment values:

   ```powershell
   pip install -r requirements.txt
   Copy-Item .env.example .env
   ```

   Replace `DJANGO_SECRET_KEY` in `.env` with a private random value before deployment. During local development, Django prints password-reset and course-enrollment confirmation emails in the runserver console unless SMTP or an email API is configured. Gmail SMTP can be configured for local or unrestricted hosts:

   ```dotenv
   DJANGO_EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
   DJANGO_EMAIL_HOST=smtp.gmail.com
   DJANGO_EMAIL_PORT=587
   DJANGO_EMAIL_USE_TLS=True
   DJANGO_EMAIL_HOST_USER=your-address@gmail.com
   DJANGO_EMAIL_HOST_PASSWORD=your-16-character-app-password
   DJANGO_DEFAULT_FROM_EMAIL="WriteBand <your-address@gmail.com>"
   ```

   Never use your normal Gmail password or commit `.env` to source control.

   **PythonAnywhere Free email:** Free accounts use an outbound HTTP proxy and allowlist. Direct Gmail SMTP is not a suitable path there; the SMTP protocol does not use that HTTP proxy, and `smtp.gmail.com` is not on the Free allowlist. Use an HTTP email API instead. The Brevo API host `api.brevo.com` is currently allowlisted. Create a Brevo API key, verify the sender address in Brevo, and set:

   ```dotenv
   DJANGO_EMAIL_BACKEND=accounts.backends.BrevoEmailBackend
   BREVO_API_KEY=your-brevo-api-key
   DJANGO_DEFAULT_FROM_EMAIL="WriteBand <your-verified-sender@example.com>"
   ```

   This backend sends through Brevo's HTTPS transactional email API and uses Python's standard HTTP proxy support. If `api.brevo.com` is not reachable from your account, request its addition to the PythonAnywhere allowlist or use a paid account with unrestricted outbound access. Never silently fall back to SMTP when API delivery fails.

   For the PythonAnywhere deployment, open the site over HTTPS and set these values in the deployed `.env`:

   ```dotenv
   DJANGO_DEBUG=False
   DJANGO_ALLOWED_HOSTS=yourusername.pythonanywhere.com
   DJANGO_CSRF_TRUSTED_ORIGINS=https://yourusername.pythonanywhere.com
   ```

   Also configure a long random `DJANGO_SECRET_KEY`, the Brevo email settings shown above, a verified sender, and at least one working AI provider key. Set `OPENROUTER_HTTP_REFERER` to the same deployed HTTPS URL if using OpenRouter. Production settings enable HTTPS redirects, secure session/CSRF cookies, and HSTS; PythonAnywhere's forwarded-protocol header is configured so Django can detect HTTPS behind its proxy. Do not use `*` for `DJANGO_ALLOWED_HOSTS`.

   **PythonAnywhere web app setup:**

   1. Create a manual Django web app with a Python version supported by Django 5.2, then clone this repository into your home directory.
   2. Create a virtual environment using the same Python version selected in the Web tab, activate it, and install `requirements.txt`.
   3. Create the project `.env` from `.env.example` and replace every deployment placeholder. Do not commit or share the `.env` file.
   4. In the Web tab's WSGI configuration file, point PythonAnywhere to the repository and `config.settings`:

      ```python
      import os
      import sys

      project_home = "/home/yourusername/WriteBand"
      if project_home not in sys.path:
          sys.path.insert(0, project_home)

      os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

      from django.core.wsgi import get_wsgi_application

      application = get_wsgi_application()
      ```

   5. In a Bash console, activate that virtual environment and run:

      ```bash
      cd /home/yourusername/WriteBand
      python manage.py check --deploy
      python manage.py migrate
      python manage.py collectstatic --noinput
      python manage.py import_bengali_dictionary
      python manage.py import_shobdo_dictionary
      ```

      Keep the SQLite database and uploaded files in the persistent project directory; do not put them in a temporary directory.

      `check --deploy` can report optional HSTS warnings W005/W021 on a shared `*.pythonanywhere.com` hostname. Keep HSTS subdomain inheritance and preload disabled there; enable them only for a custom domain when you control every affected subdomain and serve it exclusively over HTTPS.

   6. In the Web tab, set the virtualenv path and add static mappings: URL `/static/` to `/home/yourusername/WriteBand/staticfiles`, and URL `/media/` to `/home/yourusername/WriteBand/media`. Reload the web app after every code, environment, WSGI, or static-file change. Test a CSS file, a logo, an uploaded image, login, password reset, and one real email.
   7. PythonAnywhere Free restricts outbound network access. The selected AI and email API hosts must be reachable from the account: Gemini uses `generativelanguage.googleapis.com`, Groq uses `api.groq.com`, OpenRouter uses `openrouter.ai`, and Brevo uses `api.brevo.com`. If a provider is not reachable, use a plan with outbound access or ask PythonAnywhere to allow that host. AI calls and real email delivery cannot be verified until valid provider credentials and an accessible recipient inbox are configured.

   To confirm which AI providers have keys configured without exposing the keys, run:

   ```bash
   python manage.py shell -c "from config.ai_providers import configured_providers; print('configured AI providers:', ', '.join(configured_providers()) or 'none')"
   ```

   The project uses Django's staticfiles app: `STATIC_ROOT` is `staticfiles/`, so always run `collectstatic` and map that collected directory in the Web tab. Uploaded profile and question images use `MEDIA_ROOT` and need the separate `/media/` mapping.

   Reload the PythonAnywhere web app after changing its environment. Keep the trusted origin scheme (`https://`) and hostname identical to the URL students use.

   To verify the active email configuration in a PythonAnywhere Bash console, run:

   ```bash
   python manage.py shell -c "from django.conf import settings; print('backend:', settings.EMAIL_BACKEND); print('SMTP host/port/TLS:', settings.EMAIL_HOST or '(not used)', settings.EMAIL_PORT, settings.EMAIL_USE_TLS); print('SMTP credentials configured:', bool(settings.EMAIL_HOST_USER and settings.EMAIL_HOST_PASSWORD)); print('Brevo API key configured:', bool(settings.BREVO_API_KEY))"
   ```

   With the Brevo backend selected, send a real test message to an inbox you control:

   ```bash
   python manage.py shell -c "from django.conf import settings; from django.core.mail import send_mail; print('accepted:', send_mail('WriteBand delivery test', 'This is a non-OTP delivery test.', settings.DEFAULT_FROM_EMAIL, ['your-inbox@example.com'], fail_silently=False))"
   ```

   A result of `1` means the provider accepted the message, not that it reached the inbox; check Brevo's transactional logs and the recipient's spam folder. To test Gmail SMTP specifically (expected to fail on PythonAnywhere Free), use a Bash console:

   ```bash
   python manage.py shell
   ```

   ```python
   import smtplib
   import ssl
   from django.conf import settings

   smtp = smtplib.SMTP(settings.EMAIL_HOST, settings.EMAIL_PORT, timeout=settings.EMAIL_TIMEOUT)
   smtp.ehlo()
   smtp.starttls(context=ssl.create_default_context())
   smtp.ehlo()
   smtp.login(settings.EMAIL_HOST_USER, settings.EMAIL_HOST_PASSWORD)
   smtp.quit()
   ```

   This separates connection, STARTTLS, and authentication failures. Never print or paste the password or API key into logs or support messages.

3. Configure AI writing evaluation by creating a Gemini API key in [Google AI Studio](https://aistudio.google.com/apikey) and setting it in `.env`:

   ```dotenv
   GEMINI_API_KEY=your-gemini-api-key
   GEMINI_MODEL=gemini-3.6-flash
   ```

   Keep the key private and restart Django after changing `.env`. Writing evaluation and the AI tutor both try configured providers in order: Gemini, OpenRouter, then Groq. If a provider fails or returns an unusable answer, the next configured provider is tried. Configure OpenRouter and/or Groq in the following step for fallback. Prompts and responses may be sent to each provider attempted. The four criterion bands, examples, and overall band are AI estimates for practice only and are not official IELTS results. Successful evaluation reports and scores are saved for the student dashboard; this evaluation history does not save the full response, though the report may contain short quoted examples.

4. Configure chatbot providers by creating keys for [Groq](https://console.groq.com/keys) and/or [OpenRouter](https://openrouter.ai/settings/keys), then add them to `.env`:

   ```dotenv
   GROQ_API_KEY=your-groq-api-key
   GROQ_MODEL=openai/gpt-oss-20b
   OPENROUTER_API_KEY=your-openrouter-api-key
   OPENROUTER_MODEL=openai/gpt-4o
   OPENROUTER_HTTP_REFERER=http://127.0.0.1:8000
   OPENROUTER_APP_NAME=WriteBand
   ```

   No provider selection is needed in the chat. Provider plans, quotas, and prices can change, so check their current terms; usage may not be free. Keep all keys in `.env`, never in source control or chat messages.

## Reading AI tools

The Reading module can use the same configured Gemini → OpenRouter → Groq fallback. Set `READING_AI_ENABLED=True` and configure at least one provider key/model above; otherwise the Reading AI controls are hidden and AI endpoints return a clear unavailable error. The available tools are passage explanation (including Bengali support), contextual vocabulary lookup and a personal saved-word exam, a passage-aware Reading tutor, post-submission answer explanations, question-to-passage paraphrase analysis, and measured weakness analysis from completed attempts. The exam at `/reading/vocabulary/quiz/` tests every saved Reading word once, checks answers, and shows a score and review; with fewer than four saved words it uses typed answers instead of multiple choice.

AI help is blocked during an active full mock test. Answer explanations and paraphrase analysis become available after submission. Staff can also generate question drafts from a passage in Django Admin; every draft must be reviewed, and saving drafts unpublishes the test so staff must verify it before publishing again. AI-generated content is a study aid, not an official IELTS answer or score.

Reading AI sends the relevant passage/question context to the configured provider. It does not send account passwords or API keys. Validated responses are cached per student using a request hash. Request payloads are not stored as separate prompt logs, but cached AI responses and saved vocabulary are stored in the application database; tutor questions are included with their cached answers to show conversation history. Configure `READING_AI_ENABLED=False` to disable these tools.

5. Initialize the database and start Django:

   ```powershell
   python manage.py migrate
   python manage.py runserver
   ```

Open `http://127.0.0.1:8000/` to view the public feature previews. Log in or create an account to use `/practice/`, model answers, `/evaluation/`, `/chatbot/`, `/dashboard/`, and `/learning/`. Staff can use `/admin/` to manage users and review account creation/last-login times, edit questions and model answers, upload prompt images, review student responses and exam attempts, inspect AI evaluation reports, and manage public branding, homepage text, support email, and announcements. Uploaded visuals are shown to students; include relevant chart data in the prompt text because AI evaluation currently reads text, not the image. API keys remain in `.env`, not in the admin database.

## Student dashboard

The login-protected dashboard at `/dashboard/` summarizes successful AI evaluations: total count, average and highest estimated bands, Task 1 and Task 2 averages, recent history, a progress chart, recurring feedback, and practice suggestions. Timed exam attempts are not included. Reports already completed before evaluation-history storage was introduced are not backfilled; new successful evaluations appear after applying migrations.

## Advanced study tools

Signed-in students can open `/learning/` for the daily writing challenge, daily activity goal, current and best study streaks, and achievement badges. The challenge rotates through active writing prompts and is completed by saving a response. Daily goals count completed study activities, not elapsed minutes. Other tools include `/learning/vocabulary/` for a personal word list (including words saved from model answers), `/learning/vocabulary/practice/` for English-to-Bangla and Bangla-to-English beginner-word drills, and `/learning/vocabulary/test/` for a mixed-direction beginner test with a manually selected length of 1–100 questions and a final score/review. Answer checking accepts listed translations, punctuation and case differences, and a single spelling edit in a word of at least five characters; other unmatched answers remain incorrect. `/learning/dictionary/` combines the searchable English-Bengali dataset with ProjectShobdo's Bengali words, translations, meanings, pronunciation, examples, and etymology. The grammar library at `/learning/grammar/rules/` presents rules and examples for tense groups and the workbook's detailed grammar topics; `/learning/grammar/test/` lets students select one or more topics and a test length up to 100, limited to available questions, then reviews answers and explanations. `/learning/grammar/` remains available for a one-question quick drill. `/learning/favorites/` and `/learning/weakness-practice/` support prompt revision. Vocabulary practice shows the expected dictionary translation when an answer is incorrect and counts a completed test as a study activity. The Bengali-English data comes from [MinhasKamal/BengaliDictionary](https://github.com/MinhasKamal/BengaliDictionary), is provided under GPL-3.0 with its license in `learning/data/bengalidictionary/LICENSE`, and is bundled as a CSV snapshot from revision `a617dafcf0f2d00561147d4df7397b8b6d8f432c`. ProjectShobdo data is bundled under the dataset's CC BY-SA 4.0 metadata; attribution and the upstream Apache license notice are kept in `learning/data/shobdo/ATTRIBUTION.txt` and `learning/data/shobdo/LICENSE`. Run `python manage.py import_bengali_dictionary` and `python manage.py import_shobdo_dictionary` after applying migrations to load both datasets into the database. Dashboard analytics can be filtered to 7 days, 30 days, or all time and compare the selected period with the preceding period.

## Band 9-style model answers

Each starter writing prompt includes an original sample response, vocabulary explanations, and useful sentence structures. Open a prompt and select **View model answer** after attempting it. These are study examples, not official IELTS scores or a guarantee of a particular result. Add or edit the corresponding materials for new prompts in the Django admin.

## AI IELTS tutor

Signed-in students can chat without choosing a provider or tutor role. The tutor automatically tries configured providers in order and falls back to the next provider if one fails. It infers whether a question needs grammar correction, vocabulary guidance, task-response feedback, model-answer explanation, or general IELTS advice. It uses the most recently evaluated response when opened from its report, or the selected prompt and saved response when opened from a practice or model-answer page. Conversation history is session-only, limited to the latest eight exchanges, and can be cleared from the tutor page. Questions and available context are sent to each provider attempted; avoid submitting sensitive personal information.

## Full IELTS Writing exam

Signed-in users can start a 60-minute Writing exam from `/practice/exam/`. Each attempt includes a randomly selected Task 1 and Task 2 prompt, a shared countdown timer, separate live word counts, browser and server draft autosaving, and confirmation before manual submission. When time expires, the attempt is submitted automatically. Submitted attempts and responses are available from `/practice/exam/history/`, where an attempt can be opened for review.

## Database models

The current database uses Django's built-in `User` for username and email; the profile page edits those account fields directly. The requested model concepts map to:

| Concept | Current model/storage |
| --- | --- |
| User / Profile | Django `User`; no additional student profile fields |
| Question | `practice.WritingPrompt` |
| TestAttempt | `practice.WritingExamAttempt` |
| Submission | `practice.WritingResponse` |
| Evaluation | `evaluation.WritingEvaluation` (stores the score and report, not the full submitted essay) |
| ModelAnswer | Stored with its `WritingPrompt`, together with vocabulary notes and sentence structures |
| ChatSession / ChatMessage | Not stored in database; tutor conversation remains session-only |
