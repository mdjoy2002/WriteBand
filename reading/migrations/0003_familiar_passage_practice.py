from django.db import migrations


PRACTICE_SETS = (
    {
        "slug": "familiar-liar-shipyard",
        "title": "Liar Shipyard: A Warning at the Yard",
        "test_type": "general_training",
        "passage_title": "The Apprentice Who Cried Danger",
        "paragraphs": (
            "A. At Harbor Lane Shipyard, apprentice Rafiq wanted the older workers to "
            "notice him. One quiet morning he shouted that a crane cable had snapped, "
            "although he had seen no damage. The crew stopped work to check the crane, "
            "and the foreman later reminded Rafiq that a warning must be based on what "
            "someone has actually observed.",
            "B. A week later, a stack of timber began to slide near the slipway. Rafiq "
            "saw it move and called out again. Some workers hesitated because of his "
            "earlier false alarm, but the foreman looked toward the stack and stopped "
            "the nearby cart. Nobody was hurt, and the crew secured the timber.",
            "C. Rafiq admitted what he had done. The foreman asked him to help update "
            "the inspection board: every report would name the place, the hazard and "
            "what the reporter had seen. The crew agreed to listen carefully to future "
            "warnings and check them promptly.",
        ),
        "questions": (
            {
                "type": "multiple_choice",
                "prompt": "Why did the workers hesitate when Rafiq called out the second time?",
                "answers": ["B"],
                "explanation": "They remembered his earlier false warning about the crane cable.",
                "options": (
                    ("A", "They could not hear him over the harbour bells."),
                    ("B", "He had made a false warning before."),
                    ("C", "The foreman had ordered them to ignore all alarms."),
                ),
            },
            {
                "type": "true_false_not_given",
                "prompt": "Nobody was hurt when the timber began to slide.",
                "answers": ["True"],
                "explanation": "Paragraph B explicitly says nobody was hurt.",
            },
            {
                "type": "sentence_completion",
                "prompt": "The updated inspection ____ records the place and details of a hazard.",
                "answers": ["board"],
                "explanation": "The foreman asks Rafiq to update the inspection board.",
            },
            {
                "type": "matching_information",
                "prompt": "Which paragraph describes the new way of reporting a hazard?",
                "answers": ["C"],
                "explanation": "Paragraph C lists the details every report should include.",
                "options": (
                    ("A", "Paragraph A"),
                    ("B", "Paragraph B"),
                    ("C", "Paragraph C"),
                ),
            },
            {
                "type": "short_answer",
                "prompt": "What began to slide near the slipway?",
                "answers": ["a stack of timber", "timber"],
                "explanation": "Paragraph B says a stack of timber began to slide.",
            },
        ),
    },
    {
        "slug": "familiar-thirsty-crow",
        "title": "The Thirsty Crow",
        "test_type": "general_training",
        "passage_title": "A Crow Finds a Way",
        "paragraphs": (
            "A. On a hot afternoon, a crow searched for water near a dry field. It found "
            "an earthen pot beside a path. There was a little water at the bottom, but "
            "the pot was narrow and the crow could not reach it with its beak.",
            "B. The crow looked around and noticed small pebbles scattered nearby. It "
            "picked them up one at a time and dropped them into the pot. The water rose "
            "slowly as the pebbles took up space.",
            "C. After several trips, the water reached the rim. The crow drank and rested "
            "in the shade before flying on. It had solved the problem by observing what "
            "was around it and trying a patient, simple method.",
        ),
        "questions": (
            {
                "type": "multiple_choice",
                "prompt": "Why could the crow not drink from the pot at first?",
                "answers": ["A"],
                "explanation": "The water was too low for the crow to reach with its beak.",
                "options": (
                    ("A", "The water was too low."),
                    ("B", "The pot was covered with a lid."),
                    ("C", "The water had frozen."),
                ),
            },
            {
                "type": "true_false_not_given",
                "prompt": "The crow found a metal pot.",
                "answers": ["False"],
                "explanation": "Paragraph A describes an earthen pot, not a metal one.",
            },
            {
                "type": "sentence_completion",
                "prompt": "The crow dropped small ____ into the pot.",
                "answers": ["pebbles"],
                "explanation": "Paragraph B says the crow dropped pebbles into the pot.",
            },
            {
                "type": "matching_information",
                "prompt": "Which paragraph explains why the crow first had difficulty drinking?",
                "answers": ["A"],
                "explanation": "Paragraph A describes the low water and narrow pot.",
                "options": (
                    ("A", "Paragraph A"),
                    ("B", "Paragraph B"),
                    ("C", "Paragraph C"),
                ),
            },
            {
                "type": "short_answer",
                "prompt": "What did the crow use to raise the water?",
                "answers": ["pebbles", "small stones", "stones"],
                "explanation": "The crow dropped small pebbles into the pot.",
            },
        ),
    },
    {
        "slug": "familiar-lion-and-mouse",
        "title": "The Lion and the Mouse",
        "test_type": "general_training",
        "passage_title": "A Small Friend's Help",
        "paragraphs": (
            "A. A mouse ran across a sleeping lion and woke him. The lion caught the "
            "mouse under one paw. The mouse asked to be released and promised to help "
            "the lion one day, which made the lion laugh.",
            "B. The lion decided the mouse was too small to be useful, but he let it go. "
            "The mouse hurried back to its family and remembered the promise.",
            "C. Some time later, hunters left a rope net in the forest. The lion became "
            "trapped and roared for help. The mouse heard him, gnawed through the ropes "
            "with its sharp teeth and opened a way out.",
        ),
        "questions": (
            {
                "type": "multiple_choice",
                "prompt": "What did the mouse promise after the lion caught it?",
                "answers": ["C"],
                "explanation": "The mouse promised that it would help the lion one day.",
                "options": (
                    ("A", "To bring the lion food."),
                    ("B", "To find the hunters."),
                    ("C", "To help the lion one day."),
                ),
            },
            {
                "type": "true_false_not_given",
                "prompt": "The lion released the mouse.",
                "answers": ["True"],
                "explanation": "Paragraph B says the lion let the mouse go.",
            },
            {
                "type": "note_completion",
                "prompt": "Rescue: the mouse gnawed through the ____ net.",
                "answers": ["rope"],
                "explanation": "The lion was trapped in a rope net.",
            },
            {
                "type": "matching_information",
                "prompt": "Which paragraph tells how the lion escaped from the net?",
                "answers": ["C"],
                "explanation": "Paragraph C describes the mouse freeing the lion.",
                "options": (
                    ("A", "Paragraph A"),
                    ("B", "Paragraph B"),
                    ("C", "Paragraph C"),
                ),
            },
            {
                "type": "short_answer",
                "prompt": "What did the mouse use to cut the ropes?",
                "answers": ["its teeth", "sharp teeth"],
                "explanation": "The mouse gnawed the ropes with its sharp teeth.",
            },
        ),
    },
    {
        "slug": "familiar-tortoise-and-hare",
        "title": "The Tortoise and the Hare",
        "test_type": "general_training",
        "passage_title": "A Race at the Meadow",
        "paragraphs": (
            "A. A hare often boasted about how quickly he could run. One day he teased "
            "a tortoise for moving slowly. The tortoise calmly suggested a race, and the "
            "hare accepted, certain that he would win.",
            "B. At the start, the hare raced far ahead. Seeing no tortoise nearby, he "
            "decided to rest under a tree. He fell asleep while the tortoise continued "
            "along the path without stopping.",
            "C. The tortoise kept the same steady pace and reached the finish line while "
            "the hare was still asleep. When the hare woke and ran again, the race was "
            "already over.",
        ),
        "questions": (
            {
                "type": "multiple_choice",
                "prompt": "Why did the hare stop during the race?",
                "answers": ["B"],
                "explanation": "The hare thought he was far enough ahead to rest.",
                "options": (
                    ("A", "He wanted to ask for a shorter route."),
                    ("B", "He thought the tortoise was far behind."),
                    ("C", "He had lost the path."),
                ),
            },
            {
                "type": "true_false_not_given",
                "prompt": "The hare slept under a tree.",
                "answers": ["True"],
                "explanation": "Paragraph B says the hare rested and fell asleep under a tree.",
            },
            {
                "type": "sentence_completion",
                "prompt": "The tortoise continued at a ____ pace.",
                "answers": ["steady"],
                "explanation": "Paragraph C says the tortoise kept a steady pace.",
            },
            {
                "type": "matching_information",
                "prompt": "Which paragraph describes the end of the race?",
                "answers": ["C"],
                "explanation": "Paragraph C explains who reached the finish line first.",
                "options": (
                    ("A", "Paragraph A"),
                    ("B", "Paragraph B"),
                    ("C", "Paragraph C"),
                ),
            },
            {
                "type": "short_answer",
                "prompt": "Which animal reached the finish line first?",
                "answers": ["the tortoise", "tortoise"],
                "explanation": "The tortoise reached the finish line while the hare slept.",
            },
        ),
    },
    {
        "slug": "familiar-boy-who-cried-wolf",
        "title": "The Boy Who Cried Wolf",
        "test_type": "general_training",
        "passage_title": "A Shepherd's False Alarm",
        "paragraphs": (
            "A. A young shepherd watched a flock on a hillside. To make the quiet day "
            "more exciting, he shouted that a wolf was approaching. Farmers left their "
            "work and hurried up the hill, only to find that the flock was safe.",
            "B. The boy repeated the trick on another afternoon. The farmers came again "
            "and discovered that there was no danger. After that, they agreed to check "
            "the boy's claims carefully before leaving their work.",
            "C. Later, a wolf really appeared near the flock. The shepherd rang the "
            "hillside bell and called for help. The farmers did not rush at once, but "
            "the boy guided the sheep into a stone pen and kept them there until the "
            "farmers arrived.",
        ),
        "questions": (
            {
                "type": "multiple_choice",
                "prompt": "Why did the shepherd make his first false alarm?",
                "answers": ["A"],
                "explanation": "He wanted to make a quiet day more exciting.",
                "options": (
                    ("A", "He was bored and wanted excitement."),
                    ("B", "He wanted the farmers to move the flock."),
                    ("C", "He needed help repairing a bell."),
                ),
            },
            {
                "type": "true_false_not_given",
                "prompt": "The farmers came immediately when the real wolf appeared.",
                "answers": ["False"],
                "explanation": "Paragraph C says the farmers did not rush at once.",
            },
            {
                "type": "note_completion",
                "prompt": "Real danger: the boy rang the hillside ____.",
                "answers": ["bell"],
                "explanation": "The shepherd rang the hillside bell to call for help.",
            },
            {
                "type": "matching_information",
                "prompt": "Which paragraph describes the second false alarm?",
                "answers": ["B"],
                "explanation": "Paragraph B says the boy repeated the trick.",
                "options": (
                    ("A", "Paragraph A"),
                    ("B", "Paragraph B"),
                    ("C", "Paragraph C"),
                ),
            },
            {
                "type": "short_answer",
                "prompt": "Where did the boy guide the sheep for safety?",
                "answers": ["a stone pen", "stone pen"],
                "explanation": "He guided the sheep into a stone pen.",
            },
        ),
    },
    {
        "slug": "familiar-ant-and-grasshopper",
        "title": "The Ant and the Grasshopper",
        "test_type": "general_training",
        "passage_title": "Preparing for Winter",
        "paragraphs": (
            "A. During warm weather, an ant carried seeds to a dry store beneath a tree. "
            "A grasshopper nearby spent the afternoons singing and asked why the ant "
            "worked so steadily. The ant explained that food would be harder to find "
            "after the cold season began.",
            "B. The grasshopper did not make a store. He believed the warm days would "
            "continue and kept singing. When winter arrived, frost covered the field "
            "and very little food remained above ground.",
            "C. The grasshopper asked the ant for help. The ant shared a small meal and "
            "invited him to help gather seeds when spring returned. The grasshopper "
            "accepted and began planning for the next winter.",
        ),
        "questions": (
            {
                "type": "multiple_choice",
                "prompt": "Why did the ant gather seeds during warm weather?",
                "answers": ["C"],
                "explanation": "The ant expected food to be harder to find in winter.",
                "options": (
                    ("A", "The tree was about to be cut down."),
                    ("B", "The grasshopper had asked for a store."),
                    ("C", "Food would be scarce in the cold season."),
                ),
            },
            {
                "type": "true_false_not_given",
                "prompt": "The grasshopper stored food before winter.",
                "answers": ["False"],
                "explanation": "Paragraph B says the grasshopper did not make a store.",
            },
            {
                "type": "sentence_completion",
                "prompt": "The ant kept the seeds in a ____ store.",
                "answers": ["dry"],
                "explanation": "Paragraph A describes a dry store beneath a tree.",
            },
            {
                "type": "matching_information",
                "prompt": "Which paragraph tells what the ant offered to do in spring?",
                "answers": ["C"],
                "explanation": "Paragraph C says the ant invited the grasshopper to gather seeds.",
                "options": (
                    ("A", "Paragraph A"),
                    ("B", "Paragraph B"),
                    ("C", "Paragraph C"),
                ),
            },
            {
                "type": "short_answer",
                "prompt": "What season arrived when frost covered the field?",
                "answers": ["winter"],
                "explanation": "Paragraph B says frost covered the field when winter arrived.",
            },
        ),
    },
    {
        "slug": "familiar-honest-woodcutter",
        "title": "The Honest Woodcutter",
        "test_type": "general_training",
        "passage_title": "The Axe by the River",
        "paragraphs": (
            "A. While cutting wood beside a river, a woodcutter dropped his iron axe "
            "into the water. He could not see the bottom and sat on the bank, worried "
            "because the tool was needed for his work.",
            "B. A traveller heard the woodcutter's story and brought out a golden axe. "
            "The woodcutter said it was not his. The traveller then showed a silver axe, "
            "but the woodcutter again said that his own axe was iron.",
            "C. The traveller finally found the iron axe and returned it. The woodcutter "
            "thanked him and went back to work. Neighbours later praised his honesty "
            "and helped him replace a worn tool handle.",
        ),
        "questions": (
            {
                "type": "multiple_choice",
                "prompt": "What kind of axe belonged to the woodcutter?",
                "answers": ["A"],
                "explanation": "Paragraph A says he dropped his iron axe.",
                "options": (
                    ("A", "An iron axe"),
                    ("B", "A silver axe"),
                    ("C", "A golden axe"),
                ),
            },
            {
                "type": "true_false_not_given",
                "prompt": "The woodcutter claimed that the golden axe was his.",
                "answers": ["False"],
                "explanation": "Paragraph B says he told the traveller the golden axe was not his.",
            },
            {
                "type": "sentence_completion",
                "prompt": "The woodcutter dropped his axe into the ____.",
                "answers": ["river"],
                "explanation": "He dropped the axe into the river.",
            },
            {
                "type": "matching_information",
                "prompt": "Which paragraph explains how the woodcutter was rewarded by his neighbours?",
                "answers": ["C"],
                "explanation": "Paragraph C says the neighbours helped replace the worn handle.",
                "options": (
                    ("A", "Paragraph A"),
                    ("B", "Paragraph B"),
                    ("C", "Paragraph C"),
                ),
            },
            {
                "type": "short_answer",
                "prompt": "Who returned the iron axe?",
                "answers": ["the traveller", "traveller"],
                "explanation": "The traveller found the iron axe and returned it.",
            },
        ),
    },
    {
        "slug": "familiar-little-red-hen",
        "title": "The Little Red Hen",
        "test_type": "general_training",
        "passage_title": "From Grain to Bread",
        "paragraphs": (
            "A. A little red hen found a handful of grain in the yard. She asked a duck, "
            "a cat and a dog to help plant it. Each said that they were busy, so the hen "
            "planted the grain herself.",
            "B. When the grain was ready, the hen asked for help to harvest it, grind "
            "the wheat and mix the dough. The other animals declined each time. The hen "
            "finished every job with care.",
            "C. The hen baked a warm loaf. The duck, cat and dog offered to help eat it, "
            "but the hen shared the bread with her chicks and explained that helping "
            "with the work matters as much as sharing the result.",
        ),
        "questions": (
            {
                "type": "multiple_choice",
                "prompt": "What did the hen find in the yard?",
                "answers": ["B"],
                "explanation": "Paragraph A says she found a handful of grain.",
                "options": (
                    ("A", "A basket of apples"),
                    ("B", "A handful of grain"),
                    ("C", "A loaf of bread"),
                ),
            },
            {
                "type": "true_false_not_given",
                "prompt": "The other animals helped the hen grind the wheat.",
                "answers": ["False"],
                "explanation": "Paragraph B says the others declined each request.",
            },
            {
                "type": "note_completion",
                "prompt": "The hen planted the grain by ____.",
                "answers": ["herself"],
                "explanation": "The hen planted it herself after the others declined.",
            },
            {
                "type": "matching_information",
                "prompt": "Which paragraph explains who shared the baked bread?",
                "answers": ["C"],
                "explanation": "Paragraph C says the hen shared the bread with her chicks.",
                "options": (
                    ("A", "Paragraph A"),
                    ("B", "Paragraph B"),
                    ("C", "Paragraph C"),
                ),
            },
            {
                "type": "short_answer",
                "prompt": "Who ate the bread with the hen?",
                "answers": ["her chicks", "chicks"],
                "explanation": "The hen shared the bread with her chicks.",
            },
        ),
    },
    {
        "slug": "familiar-fox-and-crow",
        "title": "The Fox and the Crow",
        "test_type": "general_training",
        "passage_title": "A Compliment with a Purpose",
        "paragraphs": (
            "A. A crow found a piece of cheese and settled on a branch to eat it. A fox "
            "passing below noticed the food and began thinking of a way to get it.",
            "B. The fox praised the crow's glossy feathers and said that such a beautiful "
            "bird must have a wonderful voice. The crow felt pleased and opened its beak "
            "to sing. The cheese fell from the branch.",
            "C. The fox caught the cheese and thanked the crow for the meal. The crow "
            "realised that the fox's compliments had been a trick. It decided to be more "
            "careful about advice that was offered only to gain something.",
        ),
        "questions": (
            {
                "type": "multiple_choice",
                "prompt": "Why did the fox praise the crow?",
                "answers": ["C"],
                "explanation": "The fox wanted the crow to open its beak so the cheese would fall.",
                "options": (
                    ("A", "It wanted the crow to teach it to sing."),
                    ("B", "It wanted to share a branch."),
                    ("C", "It wanted to get the cheese."),
                ),
            },
            {
                "type": "true_false_not_given",
                "prompt": "The crow dropped the cheese when it opened its beak.",
                "answers": ["True"],
                "explanation": "Paragraph B says the cheese fell when the crow opened its beak.",
            },
            {
                "type": "sentence_completion",
                "prompt": "The crow was sitting on a ____.",
                "answers": ["branch"],
                "explanation": "Paragraph A says the crow settled on a branch.",
            },
            {
                "type": "matching_information",
                "prompt": "Which paragraph describes the crow understanding the fox's trick?",
                "answers": ["C"],
                "explanation": "Paragraph C describes the crow's realisation.",
                "options": (
                    ("A", "Paragraph A"),
                    ("B", "Paragraph B"),
                    ("C", "Paragraph C"),
                ),
            },
            {
                "type": "short_answer",
                "prompt": "What food did the crow find?",
                "answers": ["cheese", "a piece of cheese"],
                "explanation": "The crow found a piece of cheese.",
            },
        ),
    },
    {
        "slug": "familiar-golden-goose",
        "title": "The Golden Goose",
        "test_type": "general_training",
        "passage_title": "A Reward That Needed Patience",
        "paragraphs": (
            "A. A farmer and his sister cared for a goose that laid one small golden egg "
            "each morning. They sold each egg and used some of the money to repair their "
            "roof and buy seed for the next season.",
            "B. As the eggs brought steady income, the farmer became impatient. He "
            "imagined that the goose must contain many golden eggs and wanted to become "
            "rich at once. His sister advised him to wait, but he ignored her.",
            "C. The farmer discovered that the goose had no store of eggs inside it. "
            "There would be no more golden eggs, and the family had lost the source of "
            "their regular income. They learned that a steady benefit can be worth more "
            "than a risky attempt to gain everything quickly.",
        ),
        "questions": (
            {
                "type": "multiple_choice",
                "prompt": "How often did the goose lay a golden egg?",
                "answers": ["A"],
                "explanation": "Paragraph A says it laid one egg each morning.",
                "options": (
                    ("A", "Every morning"),
                    ("B", "Once each winter"),
                    ("C", "Only on market days"),
                ),
            },
            {
                "type": "true_false_not_given",
                "prompt": "The farmer's sister advised him to wait.",
                "answers": ["True"],
                "explanation": "Paragraph B says his sister advised him to wait.",
            },
            {
                "type": "table_completion",
                "prompt": "The family used some egg money to repair the ____.",
                "answers": ["roof"],
                "explanation": "Paragraph A says they used money to repair their roof.",
            },
            {
                "type": "matching_information",
                "prompt": "Which paragraph explains the family's loss?",
                "answers": ["C"],
                "explanation": "Paragraph C explains that the regular source of eggs was lost.",
                "options": (
                    ("A", "Paragraph A"),
                    ("B", "Paragraph B"),
                    ("C", "Paragraph C"),
                ),
            },
            {
                "type": "short_answer",
                "prompt": "What did the farmer want to find inside the goose?",
                "answers": ["many golden eggs", "golden eggs"],
                "explanation": "He imagined that many golden eggs were inside the goose.",
            },
        ),
    },
    {
        "slug": "familiar-lighthouse-keeper",
        "title": "The Lighthouse Keeper's Routine",
        "test_type": "academic",
        "passage_title": "A Light Through the Fog",
        "paragraphs": (
            "A. At dusk, lighthouse keeper Mara checks the lamp, the backup battery and "
            "the radio. She writes the weather and visibility in a logbook before "
            "switching on the rotating light.",
            "B. On foggy nights, the light may be hard to see from the water. Mara also "
            "uses the radio to share local conditions with boats approaching the coast. "
            "A scheduled inspection checks that the lens turns freely.",
            "C. A spare lamp is stored in a dry cabinet beside the service room. When a "
            "storm once interrupted the main power, the battery kept the light working "
            "until technicians restored electricity the following morning.",
        ),
        "questions": (
            {
                "type": "multiple_choice",
                "prompt": "What does Mara record in the logbook?",
                "answers": ["B"],
                "explanation": "She records the weather and visibility.",
                "options": (
                    ("A", "The names of every passing boat"),
                    ("B", "The weather and visibility"),
                    ("C", "The price of the spare lamp"),
                ),
            },
            {
                "type": "true_false_not_given",
                "prompt": "The backup battery worked during a power interruption.",
                "answers": ["True"],
                "explanation": "Paragraph C says the battery kept the light working during a storm.",
            },
            {
                "type": "sentence_completion",
                "prompt": "The spare lamp is kept in a ____ cabinet.",
                "answers": ["dry"],
                "explanation": "Paragraph C locates the spare lamp in a dry cabinet.",
            },
            {
                "type": "matching_information",
                "prompt": "Which paragraph describes communication with boats?",
                "answers": ["B"],
                "explanation": "Paragraph B says Mara uses the radio to share local conditions.",
                "options": (
                    ("A", "Paragraph A"),
                    ("B", "Paragraph B"),
                    ("C", "Paragraph C"),
                ),
            },
            {
                "type": "short_answer",
                "prompt": "What does a scheduled inspection check?",
                "answers": ["the lens", "lens rotation", "that the lens turns freely"],
                "explanation": "The inspection checks that the lens turns freely.",
            },
        ),
    },
    {
        "slug": "familiar-bees-and-flowers",
        "title": "How Bees Help a Garden",
        "test_type": "academic",
        "passage_title": "A Small Visitor's Work",
        "paragraphs": (
            "A. A bee visits a flower to collect nectar. As it moves between blossoms, "
            "pollen grains cling to the fine hairs on its body. The bee does not carry "
            "pollen deliberately to every flower, but some grains reach another blossom.",
            "B. When compatible pollen reaches a flower, it can help the plant form "
            "seeds. A bee colony also shares information: a returning worker's movement "
            "can indicate where food was found and how far away it is.",
            "C. Gardens with a range of flowering plants can provide food across more "
            "months of the year. Local projects often plant native species and avoid "
            "spraying flowers while pollinators are active.",
        ),
        "questions": (
            {
                "type": "multiple_choice",
                "prompt": "How can a bee help a flower as it moves between blossoms?",
                "answers": ["A"],
                "explanation": "Pollen can cling to the bee and reach another blossom.",
                "options": (
                    ("A", "It can carry pollen between flowers."),
                    ("B", "It can make the flower produce nectar."),
                    ("C", "It can keep every flower warm overnight."),
                ),
            },
            {
                "type": "true_false_not_given",
                "prompt": "The bee deliberately carries pollen to every flower it visits.",
                "answers": ["False"],
                "explanation": "Paragraph A says the bee does not carry pollen deliberately to every flower.",
            },
            {
                "type": "note_completion",
                "prompt": "Garden plan: plant native species and avoid ____ flowers during active pollination.",
                "answers": ["spraying"],
                "explanation": "Paragraph C advises avoiding spraying flowers while pollinators are active.",
            },
            {
                "type": "matching_information",
                "prompt": "Which paragraph describes how a bee shares information about food?",
                "answers": ["B"],
                "explanation": "Paragraph B describes the returning worker's movement.",
                "options": (
                    ("A", "Paragraph A"),
                    ("B", "Paragraph B"),
                    ("C", "Paragraph C"),
                ),
            },
            {
                "type": "short_answer",
                "prompt": "What do bees collect from flowers?",
                "answers": ["nectar"],
                "explanation": "Paragraph A says a bee visits a flower to collect nectar.",
            },
        ),
    },
)


def add_familiar_passages(apps, schema_editor):
    ReadingTest = apps.get_model("reading", "ReadingTest")
    ReadingPassage = apps.get_model("reading", "ReadingPassage")
    ReadingQuestion = apps.get_model("reading", "ReadingQuestion")
    ReadingAnswerOption = apps.get_model("reading", "ReadingAnswerOption")
    database = schema_editor.connection.alias

    for practice in PRACTICE_SETS:
        test = ReadingTest.objects.using(database).create(
            test_type=practice["test_type"],
            test_format="practice",
            title=practice["title"],
            slug=practice["slug"],
            description="Original short passage for focused IELTS Reading practice.",
            duration_minutes=15,
            is_published=True,
        )
        passage = ReadingPassage.objects.using(database).create(
            test=test,
            section_number=1,
            title=practice["passage_title"],
            body="\n\n".join(practice["paragraphs"]),
            instructions="Read the passage and answer all five questions.",
        )

        for number, item in enumerate(practice["questions"], 1):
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


def remove_unused_familiar_passages(apps, schema_editor):
    ReadingTest = apps.get_model("reading", "ReadingTest")
    database = schema_editor.connection.alias
    ReadingTest.objects.using(database).filter(
        slug__in=[practice["slug"] for practice in PRACTICE_SETS],
        attempts__isnull=True,
    ).delete()


class Migration(migrations.Migration):
    dependencies = [("reading", "0002_starter_practice_tests")]

    operations = [
        migrations.RunPython(add_familiar_passages, remove_unused_familiar_passages),
    ]
