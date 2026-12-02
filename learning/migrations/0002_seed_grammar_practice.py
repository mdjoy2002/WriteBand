from django.db import migrations


STARTER_QUESTIONS = (
    {
        "category": "grammar",
        "difficulty": "beginner",
        "question_text": "Each of the students ___ an essay every week.",
        "options": ["write", "writes", "are writing", "have written"],
        "correct_answer": "writes",
        "explanation": "The subject is “each,” which takes a singular verb.",
    },
    {
        "category": "grammar",
        "difficulty": "intermediate",
        "question_text": "By the time the meeting began, the guests ___.",
        "options": ["had arrived", "arrive", "have arrived", "will arrive"],
        "correct_answer": "had arrived",
        "explanation": "Use the past perfect for an event completed before another past event.",
    },
    {
        "category": "grammar",
        "difficulty": "beginner",
        "question_text": "She gave me ___ useful suggestion.",
        "options": ["a", "an", "the", "no article"],
        "correct_answer": "a",
        "explanation": "“Useful” begins with a consonant sound, so use “a.”",
    },
    {
        "category": "sentence_structure",
        "difficulty": "intermediate",
        "question_text": "The book ___ I borrowed from the library was informative.",
        "options": ["who", "where", "that", "whose"],
        "correct_answer": "that",
        "explanation": "Use “that” to introduce a defining relative clause about a thing.",
    },
    {
        "category": "sentence_structure",
        "difficulty": "intermediate",
        "question_text": "The course helps learners to plan, draft, and ___ their essays.",
        "options": ["revise", "revising", "revision", "revised"],
        "correct_answer": "revise",
        "explanation": "Keep the verbs in a parallel form: plan, draft, and revise.",
    },
    {
        "category": "grammar",
        "difficulty": "beginner",
        "question_text": "Many students are interested ___ improving their writing.",
        "options": ["at", "in", "on", "for"],
        "correct_answer": "in",
        "explanation": "The adjective “interested” is followed by the preposition “in.”",
    },
    {
        "category": "grammar",
        "difficulty": "intermediate",
        "question_text": "There is ___ evidence to support the claim.",
        "options": ["few", "many", "little", "several"],
        "correct_answer": "little",
        "explanation": "“Evidence” is uncountable; “little” describes a small amount.",
    },
    {
        "category": "grammar",
        "difficulty": "intermediate",
        "question_text": "If governments invested more, public transport ___ more reliable.",
        "options": ["becomes", "would become", "will become", "became"],
        "correct_answer": "would become",
        "explanation": "Use “would” in the result clause of this second conditional.",
    },
    {
        "category": "grammar",
        "difficulty": "intermediate",
        "question_text": "The final results ___ tomorrow.",
        "options": ["will announce", "will be announced", "announced", "are announcing"],
        "correct_answer": "will be announced",
        "explanation": "The results receive the action, so use the future passive form.",
    },
    {
        "category": "vocabulary",
        "difficulty": "advanced",
        "question_text": "Choose the best formal alternative: “The policy caused a big change.”",
        "options": [
            "The policy caused a substantial change.",
            "The policy made a huge thing.",
            "The policy did a large change.",
            "The policy caused a big changing.",
        ],
        "correct_answer": "The policy caused a substantial change.",
        "explanation": "“Substantial” is a precise formal adjective for a significant change.",
    },
)


def seed_questions(apps, schema_editor):
    Question = apps.get_model("learning", "GrammarQuestion")
    for question in STARTER_QUESTIONS:
        Question.objects.get_or_create(
            question_text=question["question_text"],
            defaults=question,
        )


class Migration(migrations.Migration):
    dependencies = [
        ("learning", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_questions, migrations.RunPython.noop),
    ]
