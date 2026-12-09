from django.db import migrations


EXTRA_QUESTIONS = {
    "familiar-liar-shipyard": (
        {
            "type": "multiple_choice",
            "prompt": "What did the foreman say a warning should be based on?",
            "answers": ["B"],
            "explanation": "Paragraph A says warnings should be based on what someone has actually observed.",
            "options": (
                ("A", "A worker's guess"),
                ("B", "What someone has observed"),
                ("C", "A rumour from another yard"),
            ),
        },
        {
            "type": "true_false_not_given",
            "prompt": "The foreman ignored the sliding timber.",
            "answers": ["False"],
            "explanation": "Paragraph B says the foreman stopped the nearby cart and the crew secured the timber.",
        },
        {
            "type": "sentence_completion",
            "prompt": "The crew secured the ____ after it began to slide.",
            "answers": ["timber"],
            "explanation": "Paragraph B says the crew secured the timber.",
        },
        {
            "type": "matching_information",
            "prompt": "Which paragraph describes the details that every hazard report should include?",
            "answers": ["C"],
            "explanation": "Paragraph C lists the place, hazard and what the reporter saw.",
            "options": (("A", "Paragraph A"), ("B", "Paragraph B"), ("C", "Paragraph C")),
        },
        {
            "type": "short_answer",
            "prompt": "What did the foreman stop near the sliding timber?",
            "answers": ["the nearby cart", "nearby cart", "the cart", "cart"],
            "explanation": "Paragraph B says the foreman stopped the nearby cart.",
        },
    ),
    "familiar-thirsty-crow": (
        {
            "type": "multiple_choice",
            "prompt": "What did the crow put into the pot?",
            "answers": ["A"],
            "explanation": "Paragraph B says the crow dropped small pebbles into the pot.",
            "options": (
                ("A", "Small pebbles"),
                ("B", "Leaves"),
                ("C", "Sand"),
            ),
        },
        {
            "type": "true_false_not_given",
            "prompt": "The water rose as the pebbles took up space.",
            "answers": ["True"],
            "explanation": "Paragraph B directly explains that the water rose as the pebbles took up space.",
        },
        {
            "type": "sentence_completion",
            "prompt": "The crow picked up the pebbles one at a ____.",
            "answers": ["time"],
            "explanation": "Paragraph B says the crow picked up pebbles one at a time.",
        },
        {
            "type": "matching_information",
            "prompt": "Which paragraph says the crow drank after the water reached the rim?",
            "answers": ["C"],
            "explanation": "Paragraph C says the crow drank after the water reached the rim.",
            "options": (("A", "Paragraph A"), ("B", "Paragraph B"), ("C", "Paragraph C")),
        },
        {
            "type": "short_answer",
            "prompt": "Where did the crow find the pot?",
            "answers": ["beside a path", "by a path", "near a path"],
            "explanation": "Paragraph A says the earthen pot was beside a path.",
        },
    ),
    "familiar-lion-and-mouse": (
        {
            "type": "multiple_choice",
            "prompt": "Why did the lion laugh at the mouse's promise?",
            "answers": ["C"],
            "explanation": "Paragraph B says the lion thought the mouse was too small to be useful.",
            "options": (
                ("A", "He had already escaped from a net."),
                ("B", "The mouse had asked to keep the paw."),
                ("C", "He thought the mouse was too small to help."),
            ),
        },
        {
            "type": "true_false_not_given",
            "prompt": "The mouse returned to its family after the lion released it.",
            "answers": ["True"],
            "explanation": "Paragraph B says the mouse hurried back to its family.",
        },
        {
            "type": "sentence_completion",
            "prompt": "The mouse gnawed through the ____ to free the lion.",
            "answers": ["ropes"],
            "explanation": "Paragraph C says the mouse gnawed through the ropes.",
        },
        {
            "type": "matching_information",
            "prompt": "Which paragraph describes how the lion became trapped?",
            "answers": ["C"],
            "explanation": "Paragraph C says hunters left a rope net and the lion became trapped in it.",
            "options": (("A", "Paragraph A"), ("B", "Paragraph B"), ("C", "Paragraph C")),
        },
        {
            "type": "short_answer",
            "prompt": "Which animal heard the lion roar?",
            "answers": ["the mouse", "mouse"],
            "explanation": "Paragraph C says the mouse heard the lion roaring for help.",
        },
    ),
    "familiar-tortoise-and-hare": (
        {
            "type": "multiple_choice",
            "prompt": "Why did the hare accept the tortoise's challenge?",
            "answers": ["A"],
            "explanation": "Paragraph A says the hare was certain that he would win.",
            "options": (
                ("A", "He was certain he would win."),
                ("B", "He wanted to find a new path."),
                ("C", "He was asked by the farmers."),
            ),
        },
        {
            "type": "true_false_not_given",
            "prompt": "The tortoise stopped to sleep during the race.",
            "answers": ["False"],
            "explanation": "Paragraph B says the tortoise continued along the path without stopping.",
        },
        {
            "type": "sentence_completion",
            "prompt": "The hare was still ____ when the tortoise reached the finish line.",
            "answers": ["asleep"],
            "explanation": "Paragraph C says the hare was still asleep when the tortoise finished.",
        },
        {
            "type": "matching_information",
            "prompt": "Which paragraph describes the hare resting during the race?",
            "answers": ["B"],
            "explanation": "Paragraph B says the hare rested under a tree and fell asleep.",
            "options": (("A", "Paragraph A"), ("B", "Paragraph B"), ("C", "Paragraph C")),
        },
        {
            "type": "short_answer",
            "prompt": "What did the hare do under the tree?",
            "answers": ["fell asleep", "slept"],
            "explanation": "Paragraph B says the hare fell asleep under the tree.",
        },
    ),
    "familiar-boy-who-cried-wolf": (
        {
            "type": "multiple_choice",
            "prompt": "What did the farmers decide after the boy's repeated trick?",
            "answers": ["B"],
            "explanation": "Paragraph B says they agreed to check his claims carefully.",
            "options": (
                ("A", "To leave the hillside permanently"),
                ("B", "To check his claims carefully"),
                ("C", "To move the flock to the coast"),
            ),
        },
        {
            "type": "true_false_not_given",
            "prompt": "A wolf really appeared near the flock later.",
            "answers": ["True"],
            "explanation": "Paragraph C says a wolf really appeared near the flock.",
        },
        {
            "type": "sentence_completion",
            "prompt": "The shepherd rang the hillside ____ to call for help.",
            "answers": ["bell"],
            "explanation": "Paragraph C says the shepherd rang the hillside bell.",
        },
        {
            "type": "matching_information",
            "prompt": "Which paragraph describes how the sheep were kept safe from the real wolf?",
            "answers": ["C"],
            "explanation": "Paragraph C says the boy guided the sheep into a stone pen.",
            "options": (("A", "Paragraph A"), ("B", "Paragraph B"), ("C", "Paragraph C")),
        },
        {
            "type": "short_answer",
            "prompt": "Where did the boy guide the sheep?",
            "answers": ["a stone pen", "stone pen"],
            "explanation": "Paragraph C says the boy guided the sheep into a stone pen.",
        },
    ),
    "familiar-ant-and-grasshopper": (
        {
            "type": "multiple_choice",
            "prompt": "What did the ant carry to its store?",
            "answers": ["C"],
            "explanation": "Paragraph A says the ant carried seeds to a dry store.",
            "options": (
                ("A", "Dry leaves"),
                ("B", "Pieces of fruit"),
                ("C", "Seeds"),
            ),
        },
        {
            "type": "true_false_not_given",
            "prompt": "The grasshopper believed the warm days would continue.",
            "answers": ["True"],
            "explanation": "Paragraph B says the grasshopper believed the warm days would continue.",
        },
        {
            "type": "sentence_completion",
            "prompt": "In winter, frost covered the ____.",
            "answers": ["field"],
            "explanation": "Paragraph B says frost covered the field.",
        },
        {
            "type": "matching_information",
            "prompt": "Which paragraph describes what the grasshopper planned to do in the next year?",
            "answers": ["C"],
            "explanation": "Paragraph C says the grasshopper began planning for the next winter.",
            "options": (("A", "Paragraph A"), ("B", "Paragraph B"), ("C", "Paragraph C")),
        },
        {
            "type": "short_answer",
            "prompt": "Where was the ant's store?",
            "answers": ["beneath a tree", "under a tree"],
            "explanation": "Paragraph A says the dry store was beneath a tree.",
        },
    ),
    "familiar-honest-woodcutter": (
        {
            "type": "multiple_choice",
            "prompt": "What did the traveller show the woodcutter first?",
            "answers": ["B"],
            "explanation": "Paragraph B says the traveller first brought out a golden axe.",
            "options": (
                ("A", "A wooden axe"),
                ("B", "A golden axe"),
                ("C", "A new handle"),
            ),
        },
        {
            "type": "true_false_not_given",
            "prompt": "The woodcutter said that the silver axe was his.",
            "answers": ["False"],
            "explanation": "Paragraph B says he told the traveller that his own axe was iron.",
        },
        {
            "type": "sentence_completion",
            "prompt": "The neighbours helped replace a worn tool ____.",
            "answers": ["handle"],
            "explanation": "Paragraph C says the neighbours helped replace a worn tool handle.",
        },
        {
            "type": "matching_information",
            "prompt": "Which paragraph describes the traveller showing the golden and silver axes?",
            "answers": ["B"],
            "explanation": "Paragraph B describes the golden axe and then the silver axe.",
            "options": (("A", "Paragraph A"), ("B", "Paragraph B"), ("C", "Paragraph C")),
        },
        {
            "type": "short_answer",
            "prompt": "Where did the woodcutter sit after losing his axe?",
            "answers": ["on the bank", "the bank", "bank"],
            "explanation": "Paragraph A says he sat on the river bank.",
        },
    ),
    "familiar-little-red-hen": (
        {
            "type": "multiple_choice",
            "prompt": "Who did the hen ask to help plant the grain?",
            "answers": ["A"],
            "explanation": "Paragraph A says she asked a duck, a cat and a dog.",
            "options": (
                ("A", "A duck, a cat and a dog"),
                ("B", "Three other hens"),
                ("C", "The farmer and his sister"),
            ),
        },
        {
            "type": "true_false_not_given",
            "prompt": "The other animals helped the hen mix the dough.",
            "answers": ["False"],
            "explanation": "Paragraph B says the other animals declined each request.",
        },
        {
            "type": "sentence_completion",
            "prompt": "The hen baked a warm ____.",
            "answers": ["loaf"],
            "explanation": "Paragraph C says the hen baked a warm loaf.",
        },
        {
            "type": "matching_information",
            "prompt": "Which paragraph describes the work of harvesting and preparing the wheat?",
            "answers": ["B"],
            "explanation": "Paragraph B describes harvesting, grinding the wheat and mixing the dough.",
            "options": (("A", "Paragraph A"), ("B", "Paragraph B"), ("C", "Paragraph C")),
        },
        {
            "type": "short_answer",
            "prompt": "Who shared the bread with the hen?",
            "answers": ["her chicks", "the chicks", "chicks"],
            "explanation": "Paragraph C says the hen shared the bread with her chicks.",
        },
    ),
    "familiar-fox-and-crow": (
        {
            "type": "multiple_choice",
            "prompt": "What did the crow do after hearing the fox's praise?",
            "answers": ["C"],
            "explanation": "Paragraph B says the crow opened its beak to sing.",
            "options": (
                ("A", "It flew to another tree."),
                ("B", "It gave the fox a feather."),
                ("C", "It opened its beak to sing."),
            ),
        },
        {
            "type": "true_false_not_given",
            "prompt": "The fox caught the cheese after it fell.",
            "answers": ["True"],
            "explanation": "Paragraph C says the fox caught the cheese.",
        },
        {
            "type": "sentence_completion",
            "prompt": "The cheese fell from the ____.",
            "answers": ["branch"],
            "explanation": "Paragraph B says the cheese fell from the branch.",
        },
        {
            "type": "matching_information",
            "prompt": "Which paragraph describes the fox praising the crow's appearance and voice?",
            "answers": ["B"],
            "explanation": "Paragraph B describes the fox's compliments.",
            "options": (("A", "Paragraph A"), ("B", "Paragraph B"), ("C", "Paragraph C")),
        },
        {
            "type": "short_answer",
            "prompt": "What did the fox want to get?",
            "answers": ["the cheese", "cheese"],
            "explanation": "Paragraph A says the fox wanted to get the crow's cheese.",
        },
    ),
    "familiar-golden-goose": (
        {
            "type": "multiple_choice",
            "prompt": "Why did the farmer become impatient?",
            "answers": ["A"],
            "explanation": "Paragraph B says he wanted to become rich at once.",
            "options": (
                ("A", "He wanted to become rich quickly."),
                ("B", "He wanted to stop buying seed."),
                ("C", "He wanted to repair the goose's nest."),
            ),
        },
        {
            "type": "true_false_not_given",
            "prompt": "The goose contained many golden eggs inside it.",
            "answers": ["False"],
            "explanation": "Paragraph C says the goose had no store of eggs inside it.",
        },
        {
            "type": "sentence_completion",
            "prompt": "The family lost its source of regular ____.",
            "answers": ["income"],
            "explanation": "Paragraph C says the family lost its source of regular income.",
        },
        {
            "type": "matching_information",
            "prompt": "Which paragraph describes the result of the farmer's decision?",
            "answers": ["C"],
            "explanation": "Paragraph C explains that the goose laid no more eggs and the family lost regular income.",
            "options": (("A", "Paragraph A"), ("B", "Paragraph B"), ("C", "Paragraph C")),
        },
        {
            "type": "short_answer",
            "prompt": "What did the family buy for the next season?",
            "answers": ["seed"],
            "explanation": "Paragraph A says they used some of the money to buy seed for the next season.",
        },
    ),
    "familiar-lighthouse-keeper": (
        {
            "type": "multiple_choice",
            "prompt": "What does Mara share with boats approaching the coast?",
            "answers": ["B"],
            "explanation": "Paragraph B says the radio is used to share local conditions.",
            "options": (
                ("A", "The price of the lamp"),
                ("B", "Local conditions"),
                ("C", "The names in the logbook"),
            ),
        },
        {
            "type": "true_false_not_given",
            "prompt": "The backup battery kept the light working during the storm.",
            "answers": ["True"],
            "explanation": "Paragraph C says the battery kept the light working until electricity was restored.",
        },
        {
            "type": "sentence_completion",
            "prompt": "Technicians restored electricity the following ____.",
            "answers": ["morning"],
            "explanation": "Paragraph C says electricity was restored the following morning.",
        },
        {
            "type": "matching_information",
            "prompt": "Which paragraph says where the spare lamp is stored?",
            "answers": ["C"],
            "explanation": "Paragraph C says the spare lamp is in a dry cabinet beside the service room.",
            "options": (("A", "Paragraph A"), ("B", "Paragraph B"), ("C", "Paragraph C")),
        },
        {
            "type": "short_answer",
            "prompt": "What did the battery keep working?",
            "answers": ["the light", "light"],
            "explanation": "Paragraph C says the battery kept the light working.",
        },
    ),
    "familiar-bees-and-flowers": (
        {
            "type": "multiple_choice",
            "prompt": "What can compatible pollen help a plant form?",
            "answers": ["C"],
            "explanation": "Paragraph B says compatible pollen can help the plant form seeds.",
            "options": (
                ("A", "A deeper flower colour"),
                ("B", "A larger bee colony"),
                ("C", "Seeds"),
            ),
        },
        {
            "type": "true_false_not_given",
            "prompt": "A range of flowering plants can provide food over more months.",
            "answers": ["True"],
            "explanation": "Paragraph C says a range of flowering plants can provide food across more months of the year.",
        },
        {
            "type": "sentence_completion",
            "prompt": "Pollen grains cling to the fine ____ on a bee's body.",
            "answers": ["hairs"],
            "explanation": "Paragraph A says pollen grains cling to the fine hairs on the bee's body.",
        },
        {
            "type": "matching_information",
            "prompt": "Which paragraph describes ways to support pollinators in gardens?",
            "answers": ["C"],
            "explanation": "Paragraph C mentions planting native species and avoiding sprays while pollinators are active.",
            "options": (("A", "Paragraph A"), ("B", "Paragraph B"), ("C", "Paragraph C")),
        },
        {
            "type": "short_answer",
            "prompt": "What species do local projects often plant?",
            "answers": ["native species"],
            "explanation": "Paragraph C says local projects often plant native species.",
        },
    ),
}


def add_questions(apps, schema_editor):
    ReadingTest = apps.get_model("reading", "ReadingTest")
    ReadingQuestion = apps.get_model("reading", "ReadingQuestion")
    ReadingAnswerOption = apps.get_model("reading", "ReadingAnswerOption")
    database = schema_editor.connection.alias

    for slug, questions in EXTRA_QUESTIONS.items():
        test = ReadingTest.objects.using(database).filter(slug=slug).first()
        if not test or test.questions.filter(question_number__gt=5).exists():
            continue
        passage = test.passages.using(database).first()
        if not passage:
            continue
        for number, item in enumerate(questions, 6):
            question = ReadingQuestion.objects.using(database).create(
                test=test,
                passage=passage,
                question_number=number,
                question_type=item["type"],
                question_text=item["prompt"],
                correct_answers=item["answers"],
                explanation=item["explanation"],
            )
            ReadingAnswerOption.objects.using(database).bulk_create(
                [
                    ReadingAnswerOption(
                        question=question,
                        label=label,
                        text=text,
                    )
                    for label, text in item.get("options", ())
                ]
            )
        if passage.instructions == "Read the passage and answer all five questions.":
            passage.instructions = "Read the passage and answer all ten questions."
            passage.save(using=database, update_fields=("instructions",))


def remove_questions(apps, schema_editor):
    ReadingTest = apps.get_model("reading", "ReadingTest")
    ReadingQuestion = apps.get_model("reading", "ReadingQuestion")
    ReadingStudentAnswer = apps.get_model("reading", "ReadingStudentAnswer")
    database = schema_editor.connection.alias

    for slug, questions in EXTRA_QUESTIONS.items():
        test = ReadingTest.objects.using(database).filter(slug=slug).first()
        if not test:
            continue
        added_questions = ReadingQuestion.objects.using(database).filter(
            test=test,
            question_text__in=[item["prompt"] for item in questions],
        )
        answered_ids = ReadingStudentAnswer.objects.using(database).filter(
            question_id__in=added_questions.values_list("pk", flat=True),
        ).values_list("question_id", flat=True)
        added_questions.exclude(pk__in=answered_ids).delete()
        if test.questions.count() == 5:
            test.passages.using(database).filter(
                instructions="Read the passage and answer all ten questions."
            ).update(instructions="Read the passage and answer all five questions.")


class Migration(migrations.Migration):
    dependencies = [
        ("reading", "0004_readingaiinteraction_savedvocabulary"),
    ]

    operations = [
        migrations.RunPython(add_questions, remove_questions),
    ]
