from .models import SiteSettings


PAGE_SUGGESTIONS = {
    "home": (
        "Start with one small Writing or Reading goal and use your feedback to choose "
        "the next step."
    ),
    "accounts": {
        "login": "Check your dashboard after signing in to continue from your recent progress.",
        "register": (
            "After creating your account, set a target band and keep your profile name current."
        ),
        "profile": (
            "Keep your name and target band up to date so your study space stays personalized."
        ),
        "password_change": (
            "Choose a unique password and keep it private, even from study partners."
        ),
        "password_change_done": (
            "Your password is updated; return to practice whenever you're ready."
        ),
        "password_reset": (
            "Use an email inbox you can access; the reset code is valid for 10 minutes."
        ),
        "password_reset_verify": "Enter the latest reset code from your email before it expires.",
        "password_reset_done": "Check your inbox and spam folder for the password reset code.",
        "password_reset_complete": (
            "Sign in with your new password, then continue from your dashboard."
        ),
    },
    "siteconfig": {
        "course_enroll": (
            "Use an email address you check so you can receive the course request update."
        ),
    },
    "practice": {
        "index": "Choose a task type that matches your goal and practise one response at a time.",
        "prompt_detail": (
            "Check the task instructions first, then organize your main ideas before drafting."
        ),
        "model_answer": (
            "Compare the structure and reasoning with your response instead of "
            "memorizing sentences."
        ),
        "exam_index": (
            "Plan roughly 20 minutes for Task 1 and 40 minutes for Task 2 in a full exam."
        ),
        "exam_session": (
            "Watch the shared timer; drafts autosave, but submit before time runs out."
        ),
        "exam_history": (
            "Review an earlier attempt and choose one recurring weakness to work on next."
        ),
        "exam_attempt_detail": "Use the attempt review to plan one focused practice session.",
    },
    "evaluation": {
        "index": (
            "Submit a complete response and treat the AI band as practice feedback, "
            "not an official score."
        ),
    },
    "chatbot": {
        "index": (
            "Ask one focused IELTS question at a time and include the relevant prompt or phrase."
        ),
    },
    "dashboard": {
        "index": (
            "Review your recent trend and weakest criterion, then choose one clear practice goal."
        ),
        "history": (
            "Look for feedback that repeats across attempts and practise that skill deliberately."
        ),
    },
    "learning": {
        "index": (
            "A short daily session, one saved word, or one challenge can keep your "
            "progress moving."
        ),
        "favorites": "Try a saved prompt again before opening its model answer.",
        "vocabulary": (
            "Save useful words with a meaning or example that will help you recall them later."
        ),
        "vocabulary_practice": (
            "Try translating from memory first, then check the meaning and direction."
        ),
        "vocabulary_test": "Take the test without a dictionary, then review every missed answer.",
        "own_vocabulary_test": (
            "Your saved words make this test personal; revisit missed words after you finish."
        ),
        "dictionary": (
            "Check example usage as well as translation so you choose a word that "
            "fits the context."
        ),
        "grammar": (
            "Use the quick drill to spot a gap, then review the rule behind any missed answer."
        ),
        "grammar_guide": (
            "After reading a rule, write one original sentence before moving to the test."
        ),
        "grammar_test": (
            "Choose topics that match your recent mistakes and read the explanations afterward."
        ),
        "daily_challenge": (
            "Save your completed response so today's writing challenge counts toward "
            "your progress."
        ),
        "weakness_practice": (
            "Focus on one recurring weakness, revise your response, and compare the improvement."
        ),
    },
    "reading": {
        "index": (
            "Choose Academic or General Training practice and check the question "
            "types before you begin."
        ),
        "history": (
            "Review the passage evidence behind missed answers before starting another test."
        ),
        "test_detail": (
            "Check the test format and time limit so you can plan each passage calmly."
        ),
        "attempt": (
            "Use passage keywords to locate evidence, save your answers, and ask the "
            "tutor when stuck."
        ),
        "result": "Compare each answer with the passage evidence and note useful paraphrases.",
        "vocabulary": (
            "Save unfamiliar words from passages, then revisit them with the vocabulary quiz."
        ),
        "vocabulary_quiz": (
            "Try recalling each saved word before checking the options or explanation."
        ),
        "admin_preview": (
            "Before publishing, verify passage order, question numbering, and accepted answers."
        ),
    },
}

APP_SUGGESTIONS = {
    "accounts": (
        "Keep your account details current and use the dashboard to continue your study plan."
    ),
    "practice": (
        "Read the task carefully, practise with focus, and use feedback to guide your next draft."
    ),
    "evaluation": (
        "Use detailed feedback to decide what to practise next; AI scores are estimates."
    ),
    "chatbot": (
        "Ask a clear question about IELTS and use the reply as a guide for your own practice."
    ),
    "dashboard": (
        "Use your progress history to choose one specific skill for your next study session."
    ),
    "learning": (
        "Practise regularly and review saved vocabulary or grammar topics to strengthen recall."
    ),
    "reading": (
        "Use passage evidence to check answers and review explanations after each attempt."
    ),
    "siteconfig": "Check the enrollment details and use an email address you can access.",
}


def _get_page_suggestion(app_name, url_name):
    if url_name == "home":
        return PAGE_SUGGESTIONS["home"]
    return PAGE_SUGGESTIONS.get(app_name, {}).get(url_name) or APP_SUGGESTIONS.get(
        app_name,
        "Take one focused step on this page and use what you learn in your next practice session.",
    )


def site_settings(request):
    context = {
        "site_settings": SiteSettings.objects.filter(pk=1).first()
        or SiteSettings()
    }
    if request.user.is_authenticated:
        resolver_match = getattr(request, "resolver_match", None)
        app_name = getattr(resolver_match, "app_name", "") or ""
        url_name = getattr(resolver_match, "url_name", "") or ""
        context["display_name"] = (
            request.user.get_full_name().strip() or request.user.get_username()
        )
        context["page_suggestion"] = _get_page_suggestion(app_name, url_name)
    return context
