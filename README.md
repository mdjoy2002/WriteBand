# WriteBand

WriteBand is a Django IELTS writing practice app. Its public homepage previews the available features; using the practice library, model answers, AI evaluation, AI tutor, dashboard, and study tools requires an account and login. It includes email-verified account registration, login with either username or email, logout, OTP-based password reset, profile editing, and password change. Signup and password-reset codes expire after 10 minutes; password-reset verification also activates a pending signup. Users can request replacement codes when needed. The practice library has 14 starter prompts across Academic Task 1, General Training Task 1, and Writing Task 2, with a timer, word counter, browser draft autosave, account-based response saving, and optional question-image uploads. Signed-in users can request Gemini-generated IELTS writing feedback and discuss their current prompt, response, report, or model answer with the AI tutor.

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

   Replace `DJANGO_SECRET_KEY` in `.env` with a private random value before deployment. During local development, Django prints verification and password-reset emails in the runserver console. Gmail SMTP can be configured for local or unrestricted hosts:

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
   DJANGO_ALLOWED_HOSTS=writeband.pythonanywhere.com
   DJANGO_CSRF_TRUSTED_ORIGINS=https://writeband.pythonanywhere.com
   ```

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

   Keep the key private and restart Django after changing `.env`. Evaluation sends the selected IELTS prompt and submitted response to Google Gemini. The four criterion bands, examples, and overall band are AI estimates for practice only and are not official IELTS results. Successful evaluation reports and scores are saved for the student dashboard; this evaluation history does not save the full response, though the report may contain short quoted examples.

4. Configure chatbot providers by creating keys for [Groq](https://console.groq.com/keys) and/or [OpenRouter](https://openrouter.ai/settings/keys), then add them to `.env`:

   ```dotenv
   GROQ_API_KEY=your-groq-api-key
   GROQ_MODEL=openai/gpt-oss-20b
   OPENROUTER_API_KEY=your-openrouter-api-key
   OPENROUTER_MODEL=openai/gpt-oss-20b
   ```

   The chatbot automatically tries configured providers in order (OpenRouter, then Groq). If one fails, it tries the next; no provider selection is needed in the chat. Chat data may be sent to each provider attempted. Provider plans, quotas, and prices can change, so check their current terms; usage may not be free. Keep all keys in `.env`, never in source control or chat messages.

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
