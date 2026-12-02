from django.db import migrations


TOPIC_DATA = (
    (
        "Present tenses",
        "present-tenses",
        "Present simple and present continuous",
        "Use the present simple for routines and general facts. Use the present continuous for actions happening now or around now.",
        "The number of visitors increases each summer.",
        "The number of visitors is increase each summer.",
    ),
    (
        "Past tenses",
        "past-tenses",
        "Past simple and past continuous",
        "Use the past simple for a finished past event. Use the past continuous for an action in progress at a past time.",
        "We were waiting for the bus when the rain started.",
        "We are waiting for the bus yesterday.",
    ),
    (
        "Perfect tenses",
        "perfect-tenses",
        "Perfect forms",
        "Use the past perfect for an event completed before another past event. Use the present perfect for a past event connected to the present.",
        "By the time the lecture began, the students had taken their seats.",
        "By the time the lecture began, the students have taken their seats.",
    ),
    (
        "Future forms",
        "future-forms",
        "Choosing a future form",
        "Use will for predictions or decisions made at the moment, going to for intentions or clear evidence, and the present continuous for arrangements.",
        "The committee is meeting the applicants tomorrow.",
        "The committee meet the applicants tomorrow (for a fixed arrangement).",
    ),
    (
        "Modal verbs",
        "modal-verbs",
        "Modal verb + base form",
        "A modal verb is followed by the base form of a verb, without to or an -s ending.",
        "Every applicant must provide an email address.",
        "Every applicant must provides an email address.",
    ),
    (
        "Conditionals",
        "conditionals",
        "Match the conditional to its meaning",
        "Use zero conditional for general results, first conditional for realistic possibilities, second for imagined situations, and third for unreal past events.",
        "If the council improves the service, more people will use it.",
        "If the council will improve the service, more people use it.",
    ),
    (
        "Articles",
        "articles",
        "A, an, the, or no article",
        "Use a or an for a singular countable noun introduced for the first time, choosing by sound. Use the for a specific noun and no article for plural or uncountable nouns in general.",
        "An engineer proposed a new bridge for the town.",
        "A engineer proposed a new bridge for the town.",
    ),
    (
        "Prepositions",
        "prepositions",
        "Common preposition patterns",
        "Some words are followed by a conventional preposition. Learn the complete phrase, such as depend on, interested in, or responsible for.",
        "Many commuters depend on public transport.",
        "Many commuters depend of public transport.",
    ),
    (
        "Subject-verb agreement",
        "subject-verb-agreement",
        "Make the verb agree with its subject",
        "A singular subject takes a singular verb and a plural subject takes a plural verb. The subject, not a nearby noun, determines the verb form.",
        "The list of proposed changes is on the noticeboard.",
        "The list of proposed changes are on the noticeboard.",
    ),
    (
        "Countable and uncountable",
        "countable-and-uncountable",
        "Choose a quantifier that matches the noun",
        "Use many and few with plural countable nouns. Use much and little with uncountable nouns.",
        "There is little information about the new route.",
        "There are few information about the new route.",
    ),
    (
        "Comparatives",
        "comparatives",
        "Forming comparisons",
        "Use -er with many short adjectives and more with many longer adjectives. Use than to introduce the second item being compared.",
        "The northern route is shorter than the coastal route.",
        "The northern route is more shorter than the coastal route.",
    ),
    (
        "Superlatives",
        "superlatives",
        "Comparing three or more things",
        "Use the superlative form to identify the highest or lowest degree in a group. Many short adjectives take -est; longer ones use most or least.",
        "This was the busiest month of the year.",
        "This was the most busiest month of the year.",
    ),
    (
        "Passive voice",
        "passive-voice",
        "Build the passive voice",
        "Form the passive with the appropriate tense of be followed by the past participle. Use it when the receiver of an action is the focus.",
        "The survey results were published in April.",
        "The survey results published in April (when the passive is needed).",
    ),
    (
        "Reported speech",
        "reported-speech",
        "Report what someone said",
        "When reporting past speech, a present-tense verb often shifts one step back in time; adjust pronouns and time expressions to fit the context.",
        "Mina said that she needed more time.",
        "Mina said that I need more time (when referring to Mina's original words).",
    ),
    (
        "Prepositions of time",
        "prepositions-of-time",
        "At, on, and in for time",
        "Use at for clock times, on for days and dates, and in for months, years, and longer periods.",
        "The results will be announced on Friday.",
        "The results will be announced at Friday.",
    ),
    (
        "Prepositions of place",
        "prepositions-of-place",
        "At, on, and in for place",
        "Use in for an enclosed area or larger location, on for a surface, and at for a particular point or place of activity.",
        "The documents are in the top drawer.",
        "The documents are on the top drawer.",
    ),
    (
        "Gerund and infinitive",
        "gerund-and-infinitive",
        "Know which verb form follows",
        "Some verbs are followed by a gerund (-ing), while others take to plus the base verb. Learn the pattern with each verb.",
        "They decided to postpone the meeting.",
        "They decided postponing the meeting.",
    ),
    (
        "Relative clauses",
        "relative-clauses",
        "Choose a relative word",
        "Use who for people, which for things, and that for people or things in many defining clauses. Use whose to show possession.",
        "The researcher who led the study presented its findings.",
        "The researcher which led the study presented its findings.",
    ),
    (
        "Word order",
        "word-order",
        "Keep a clear English sentence order",
        "A basic statement usually places the subject before the verb and the object after it. Place adverbs where their meaning is clear.",
        "The council carefully reviewed the proposal.",
        "Carefully the proposal reviewed the council.",
    ),
    (
        "Questions",
        "questions",
        "Form questions with an auxiliary",
        "In most questions, place an auxiliary verb before the subject. Use do, does, or did when the main verb has no other auxiliary.",
        "Where did the visitors stay?",
        "Where the visitors stayed?",
    ),
    (
        "Some and any",
        "some-and-any",
        "Use some and any appropriately",
        "Some is common in affirmative statements and offers; any is common in negatives and questions. Context can allow exceptions.",
        "We have some time before the interview.",
        "We have any time before the interview.",
    ),
    (
        "Present perfect or past simple",
        "present-perfect-or-past-simple",
        "Choose a finished or connected time",
        "Use the past simple with a finished time period. Use the present perfect when the time is unfinished or the result matters now.",
        "She submitted the application yesterday.",
        "She has submitted the application yesterday.",
    ),
    (
        "Used to",
        "used-to",
        "Describe past habits with used to",
        "Use used to plus the base verb for past habits or states that are no longer true. After did, use use to.",
        "Did the family use to live near the station?",
        "Did the family used to live near the station?",
    ),
)


QUESTION_DATA = (
    ("present-tenses", "At present, the researchers ___ the final set of responses.", ["analyze", "are analyzing", "analyzed", "have analyze"], "are analyzing", "The phrase at present points to an action happening now."),
    ("present-tenses", "The library ___ at 8 a.m. on weekdays.", ["opens", "is opening", "opened", "has opened"], "opens", "A regular schedule takes the present simple."),
    ("past-tenses", "At 9 p.m. last night, we ___ for the delayed train.", ["wait", "waited", "were waiting", "have waited"], "were waiting", "The past continuous describes an action in progress at a past time."),
    ("past-tenses", "The city ___ a new cycle lane in 2021.", ["introduces", "introduced", "has introduced", "will introduce"], "introduced", "A finished event at a stated past time takes the past simple."),
    ("perfect-tenses", "By the time the guests arrived, the host ___ dinner.", ["prepared", "has prepared", "had prepared", "will prepare"], "had prepared", "The dinner was ready before another past event, so use the past perfect."),
    ("perfect-tenses", "The team ___ three reports so far this month.", ["writes", "wrote", "has written", "had wrote"], "has written", "So far this month connects completed work to the current period."),
    ("future-forms", "Look at the heavy clouds; it ___ soon.", ["rains", "is going to rain", "rained", "has rained"], "is going to rain", "A prediction based on present evidence commonly uses going to."),
    ("future-forms", "We ___ the project adviser at ten tomorrow; it is already arranged.", ["meet", "met", "are meeting", "have met"], "are meeting", "The present continuous can describe a fixed future arrangement."),
    ("modal-verbs", "Visitors ___ show identification before entering the laboratory.", ["must", "must to", "must showing", "must shows"], "must", "A modal is followed directly by the base verb show."),
    ("modal-verbs", "You ___ use a phone during the examination; it is forbidden.", ["must not", "do not have", "might", "could"], "must not", "Must not expresses prohibition."),
    ("conditionals", "If ice ___, it turns into water.", ["melt", "melts", "will melt", "would melt"], "melts", "The zero conditional uses present simple in both clauses for a general fact."),
    ("conditionals", "If the town added more buses, fewer residents ___ by car.", ["travel", "will travel", "would travel", "travelled"], "would travel", "The second conditional uses would plus the base verb for an imagined result."),
    ("articles", "They interviewed ___ architect about the station design.", ["a", "an", "the", "no article"], "an", "Architect begins with a vowel sound, so use an."),
    ("articles", "___ moon was visible above the hills last night.", ["A", "An", "The", "No article"], "The", "The refers to the specific, unique moon."),
    ("prepositions", "Several families depend ___ the local clinic.", ["at", "on", "with", "by"], "on", "The standard phrase is depend on."),
    ("prepositions", "The manager is responsible ___ checking the final figures.", ["for", "to", "at", "with"], "for", "The adjective responsible is followed by for."),
    ("subject-verb-agreement", "Neither of the proposed routes ___ the historic district.", ["cross", "crosses", "are crossing", "have crossed"], "crosses", "Neither is treated as singular in this sentence."),
    ("subject-verb-agreement", "The quality of these recordings ___ improved.", ["have", "are", "has", "were"], "has", "The head of the subject is quality, which is singular."),
    ("countable-and-uncountable", "There is not ___ evidence to support the claim.", ["many", "several", "much", "few"], "much", "Evidence is uncountable, so much is appropriate."),
    ("countable-and-uncountable", "The survey received ___ useful suggestions.", ["much", "a little", "several", "less"], "several", "Suggestions is a plural countable noun."),
    ("comparatives", "This path is ___ than the road beside it.", ["narrow", "narrower", "narrowest", "more narrowest"], "narrower", "A short adjective commonly forms its comparative with -er."),
    ("comparatives", "The second proposal is ___ practical than the first.", ["most", "more", "much", "many"], "more", "Use more before this longer adjective to form a comparative."),
    ("superlatives", "January was the ___ month recorded in the table.", ["cold", "colder", "coldest", "most cold"], "coldest", "Use the superlative form to identify the extreme in a group."),
    ("superlatives", "Of the three plans, this one is the ___ expensive.", ["less", "least", "little", "fewest"], "least", "Least forms the superlative of a small amount or degree."),
    ("passive-voice", "The council approved the plan last week. The plan ___ last week.", ["approved", "was approved", "is approving", "has approve"], "was approved", "The past passive is was or were plus the past participle."),
    ("passive-voice", "Many languages ___ in this region.", ["speak", "are spoken", "spoke", "are speaking"], "are spoken", "Use be plus the past participle when the languages receive the action."),
    ("reported-speech", "Lena said, \"I feel better.\" Lena said that she ___ better.", ["feels", "felt", "will feel", "has feel"], "felt", "In a past reporting context, present simple commonly shifts to past simple."),
    ("reported-speech", "Omar said, \"I have finished.\" Omar said that he ___ finished.", ["has", "had", "is", "will have"], "had", "Present perfect commonly shifts to past perfect in reported speech."),
    ("prepositions-of-time", "The workshop begins ___ Thursday afternoon.", ["at", "on", "in", "by"], "on", "Use on with a day and part of that day."),
    ("prepositions-of-time", "The train is scheduled to arrive ___ 6:20.", ["at", "on", "in", "for"], "at", "Use at with a specific clock time."),
    ("prepositions-of-place", "The signed forms are ___ the blue folder.", ["at", "in", "on", "by"], "in", "Use in for something inside a container."),
    ("prepositions-of-place", "A small notice is attached ___ the door.", ["in", "at", "on", "under"], "on", "Use on for something attached to a surface."),
    ("gerund-and-infinitive", "The committee postponed ___ a final decision.", ["make", "to make", "making", "made"], "making", "Postpone is followed by a gerund."),
    ("gerund-and-infinitive", "They hope ___ the new centre next year.", ["open", "opening", "to open", "opened"], "to open", "Hope is followed by an infinitive with to."),
    ("relative-clauses", "The engineer ___ designed the footbridge explained the plan.", ["which", "who", "where", "whose"], "who", "Use who for a person."),
    ("relative-clauses", "This is the report ___ we discussed yesterday.", ["who", "where", "that", "whose"], "that", "That can introduce a defining relative clause about a thing."),
    ("word-order", "Choose the correctly ordered sentence.", ["The team carefully checked the figures.", "The figures carefully the team checked.", "Checked carefully the team the figures.", "The team the figures checked carefully."], "The team carefully checked the figures.", "The standard statement order is subject, verb, then object; the adverb modifies checked."),
    ("word-order", "Choose the sentence with the usual adjective order.", ["They bought a wooden small table.", "They bought a small wooden table.", "They bought a table wooden small.", "They bought small a wooden table."], "They bought a small wooden table.", "An opinion or size adjective usually comes before a material adjective."),
    ("questions", "How long ___ at this university?", ["you have studied", "have you studied", "did you studied", "you studied"], "have you studied", "Place the auxiliary have before the subject in a present perfect question."),
    ("questions", "Where ___ the visitors go after the museum?", ["did", "does", "were", "have"], "did", "Use did before the subject for a past simple question."),
    ("some-and-any", "We still have ___ time to revise the introduction.", ["any", "some", "many", "few"], "some", "Some is natural in an affirmative statement."),
    ("some-and-any", "Are there ___ seats available near the front?", ["some", "any", "much", "little"], "any", "Any is commonly used in questions about availability."),
    ("present-perfect-or-past-simple", "The researchers published their findings ___ 2020.", ["since", "for", "in", "already"], "in", "A finished year takes the past simple, and in introduces the year."),
    ("present-perfect-or-past-simple", "I ___ the application already, so you can review it now.", ["sent", "have sent", "send", "had send"], "have sent", "The present result is relevant now, so the present perfect fits."),
    ("used-to", "My grandparents ___ in the countryside, but now they live in the city.", ["use to live", "used to live", "are used live", "used living"], "used to live", "Use used to plus the base verb for a past state that has changed."),
    ("used-to", "Did your family ___ near the old station?", ["used to live", "use to live", "using to live", "uses to live"], "use to live", "After did, use the base form use to."),
)


LEGACY_TOPIC_ASSIGNMENTS = (
    (
        "Each of the students ___ an essay every week.",
        "subject-verb-agreement",
    ),
    (
        "By the time the meeting began, the guests ___.",
        "perfect-tenses",
    ),
    (
        "She gave me ___ useful suggestion.",
        "articles",
    ),
    (
        "The book ___ I borrowed from the library was informative.",
        "relative-clauses",
    ),
    (
        "The course helps learners to plan, draft, and ___ their essays.",
        "word-order",
    ),
    (
        "Many students are interested ___ improving their writing.",
        "prepositions",
    ),
    (
        "There is ___ evidence to support the claim.",
        "countable-and-uncountable",
    ),
    (
        "If governments invested more, public transport ___ more reliable.",
        "conditionals",
    ),
    (
        "The final results ___ tomorrow.",
        "future-forms",
    ),
)


def seed_grammar_content(apps, schema_editor):
    Topic = apps.get_model("learning", "GrammarTopic")
    Rule = apps.get_model("learning", "GrammarRule")
    Question = apps.get_model("learning", "GrammarQuestion")
    topics = {}

    for sort_order, topic_data in enumerate(TOPIC_DATA, start=1):
        name, slug, title, explanation, example, common_mistake = topic_data
        topic, _ = Topic.objects.update_or_create(
            slug=slug,
            defaults={
                "name": name,
                "sort_order": sort_order,
                "is_active": True,
            },
        )
        topics[slug] = topic
        Rule.objects.get_or_create(
            topic=topic,
            title=title,
            defaults={
                "explanation": explanation,
                "example": example,
                "common_mistake": common_mistake,
                "is_active": True,
            },
        )

    for slug, question_text, options, correct_answer, explanation in QUESTION_DATA:
        Question.objects.get_or_create(
            question_text=question_text,
            defaults={
                "category": "grammar",
                "topic": topics[slug],
                "difficulty": "beginner",
                "options": options,
                "correct_answer": correct_answer,
                "explanation": explanation,
                "is_active": True,
            },
        )

    for question_text, slug in LEGACY_TOPIC_ASSIGNMENTS:
        Question.objects.filter(question_text=question_text).update(
            topic=topics[slug]
        )


class Migration(migrations.Migration):
    dependencies = [
        ("learning", "0005_grammartopic_grammarrule_grammarquestion_topic"),
    ]

    operations = [
        migrations.RunPython(seed_grammar_content, migrations.RunPython.noop),
    ]
