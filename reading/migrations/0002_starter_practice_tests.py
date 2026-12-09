from django.db import migrations


STARTER_TESTS = (
    {
        "test_type": "academic",
        "title": "Academic Reading Starter: Cooler Streets",
        "slug": "academic-reading-starter-cooler-streets",
        "description": (
            "An original three-passage practice set covering all 14 IELTS Reading "
            "question formats."
        ),
        "passages": (
            (
                1,
                "A Cooler Street",
                (
                    "A. In 2018, the city began a shade pilot on North Avenue, a six-block "
                    "corridor with several bus stops and few continuous tree canopies. "
                    "Sensors later showed that pavement beneath the new trees averaged "
                    "four degrees Celsius cooler than nearby exposed paving on sunny "
                    "afternoons. The project aimed to make walking and waiting more "
                    "comfortable; it was not designed to reduce traffic.",
                    "B. Every May, volunteers record canopy cover and trunk width at marked "
                    "points. West City College trains the volunteers and supplies their "
                    "field kits. The survey is scheduled after most street trees have "
                    "leafed out, so teams can compare similar conditions from year to year.",
                    "C. Researchers recommend planting first where gaps in shade affect "
                    "walking routes. They do not call for a large tree on every street. "
                    "Volunteers may measure trees on public land; written permission is "
                    "needed before entering privately owned land.",
                ),
                "Read the passage and answer the questions. Select one answer unless the question says otherwise.",
            ),
            (
                2,
                "Planning the Canopy Survey",
                (
                    "The college team maps shade gaps alongside bus stops, footpaths and "
                    "schools. Its report distinguishes a route that is busy from one that "
                    "is uncomfortable at midday; the two do not always overlap. Local "
                    "residents can suggest locations, but the final map is checked against "
                    "the same measuring points used in earlier surveys.",
                    "A short training session shows volunteers how to measure trunk width "
                    "without damaging bark. Teams record the date, weather and location "
                    "with each reading. If a tree is on private land, volunteers do not "
                    "enter the property unless the owner has provided written permission.",
                ),
                "Use the passage to identify the people, places and details requested.",
            ),
            (
                3,
                "From Survey to Planting",
                (
                    "The 2024 baseline found that 18 percent of the priority walking "
                    "network was shaded at midday. The city has set a target of 35 percent "
                    "by 2030. Planners use the gap map to choose planting corridors, "
                    "starting with routes where people have few shaded alternatives.",
                    "During construction, temporary barriers protect tree roots while "
                    "leaving the pedestrian path clear. Once a site is prepared, crews "
                    "plant the selected trees and fit small water tanks to support them "
                    "through dry weeks. The city will repeat the canopy survey each May "
                    "to measure progress.",
                ),
                "Complete the final questions using information from the passage.",
            ),
        ),
        "questions": (
            (
                1, 1, "multiple_choice",
                "What was the main aim of the North Avenue pilot?",
                ["B"],
                "The passage says the pilot aimed to make walking and waiting more comfortable.",
                (("A", "To reduce the number of buses"), ("B", "To make walking and waiting more comfortable"), ("C", "To increase traffic speed")),
            ),
            (
                2, 1, "true_false_not_given",
                "The North Avenue pilot began in 2019.",
                ["False"],
                "It began in 2018.",
                (),
            ),
            (
                3, 1, "yes_no_not_given",
                "The researchers recommend planting a large tree on every street.",
                ["No"],
                "They recommend prioritising shade gaps on walking routes, not planting on every street.",
                (),
            ),
            (
                4, 1, "matching_headings",
                "Choose the best heading for paragraph B.",
                ["B"],
                "Paragraph B explains how volunteers carry out a repeatable survey.",
                (("A", "A new bus network"), ("B", "A repeatable volunteer survey"), ("C", "The cost of replacing old trees")),
            ),
            (
                5, 1, "matching_information",
                "Which paragraph reports a comparison of pavement temperatures?",
                ["A"],
                "Paragraph A reports the temperature difference beneath trees and on exposed paving.",
                (("A", "Paragraph A"), ("B", "Paragraph B"), ("C", "Paragraph C")),
            ),
            (
                6, 2, "matching_features",
                "Which organisation supplies the volunteers' field kits?",
                ["B"],
                "West City College trains the volunteers and supplies their field kits.",
                (("A", "The city transport office"), ("B", "West City College"), ("C", "The residents' association")),
            ),
            (
                7, 2, "matching_sentence_endings",
                "The survey takes place in May because",
                ["A"],
                "The text says most street trees have leafed out by May.",
                (("A", "most street trees have leafed out."), ("B", "bus services are reduced."), ("C", "the city closes its parks.")),
            ),
            (
                8, 2, "sentence_completion",
                "Volunteers record the width of each tree's ____.",
                ["trunk"],
                "The survey records trunk width.",
                (),
            ),
            (
                9, 2, "summary_completion",
                "The planting plan gives priority to ____ routes with gaps in shade.",
                ["walking"],
                "The plan prioritises walking routes.",
                (),
            ),
            (
                10, 2, "note_completion",
                "Permission: written permission is required before entering ____ land.",
                ["privately owned", "private"],
                "The passage says written permission is needed before entering privately owned land.",
                (),
            ),
            (
                11, 3, "table_completion",
                "Shaded walking-network target for 2030: ____ percent.",
                ["35", "35%"],
                "The city target is 35 percent by 2030.",
                (),
            ),
            (
                12, 3, "flow_chart_completion",
                "Survey shade → map gaps → choose corridors → ____ the selected trees.",
                ["plant"],
                "After a site is prepared, crews plant the selected trees.",
                (),
            ),
            (
                13, 3, "diagram_label_completion",
                "Temporary barriers are placed around tree ____ during construction.",
                ["roots"],
                "The barriers protect tree roots.",
                (),
            ),
            (
                14, 3, "short_answer",
                "What do crews fit to support young trees during dry weeks?",
                ["small water tanks", "water tanks"],
                "Crews fit small water tanks to support the new trees.",
                (),
            ),
        ),
    },
    {
        "test_type": "general_training",
        "title": "General Training Reading Starter: Local Services",
        "slug": "general-training-reading-starter-local-services",
        "description": (
            "An original three-section practice set covering all 14 IELTS Reading "
            "question formats."
        ),
        "passages": (
            (
                1,
                "Harbourview Library",
                (
                    "A. The main building is open Monday to Friday from 9 am to 6 pm and "
                    "on Saturday from 10 am to 4 pm. It is closed on Sundays. On the first "
                    "Monday of each month, the children's reading room opens at noon while "
                    "staff prepare for the afternoon story session.",
                    "B. Print books may be borrowed for three weeks. Members with a "
                    "digital card can borrow electronic books from home through the "
                    "library portal. A title may be renewed twice unless another reader "
                    "has placed a hold.",
                    "C. The art room is available to registered after-school groups on "
                    "weekdays between 3 pm and 5 pm. Groups should email a booking request "
                    "at least five working days in advance. Card holders may also reserve "
                    "a small meeting room by the hour.",
                ),
                "Read the service information and choose or write the requested answers.",
            ),
            (
                2,
                "Riverside Volunteer Garden",
                (
                    "New volunteers choose a role such as watering, seed sorting or path "
                    "repairs. The coordinator, Mina, distributes shared tools every "
                    "Tuesday. Saira manages bookings and sends a confirmation email for "
                    "each accepted shift.",
                    "Leon, the safety lead, gives every new volunteer a short induction. "
                    "Volunteers sign in at the shed, show their membership card and wear "
                    "closed-toe shoes. No previous gardening experience is required.",
                    "If heavy rain is forecast, a notice is posted by 7 am. The shift then "
                    "moves from the outdoor beds to the potting shed. The south bed was "
                    "recently replanted with native herbs because it receives strong "
                    "summer sun and dries quickly.",
                ),
                "Use the garden notice to complete the questions.",
            ),
            (
                3,
                "Cedar Grove Repair Workshop",
                (
                    "A basic bicycle tyre check is free. A chain tune-up costs $12; any "
                    "replacement parts are charged separately. The workshop is open "
                    "Tuesday to Saturday, and customers can book by submitting the online "
                    "form and selecting an available time.",
                    "After a booking is received, staff send an email confirmation. "
                    "Customers should arrive ten minutes early and leave their bicycle "
                    "at the numbered repair bay shown in the email.",
                    "Bay 3 has a wall-mounted pump marked on the workshop map. The "
                    "reception desk can be reached by telephone on 604-555-0186. Visitors "
                    "waiting for a repair may sit on the blue bench beside the entrance.",
                ),
                "Answer the final questions using the workshop information.",
            ),
        ),
        "questions": (
            (
                1, 1, "multiple_choice",
                "What can a member do with a digital card?",
                ["B"],
                "The card lets members borrow electronic books from home.",
                (("A", "Reserve a bicycle repair bay"), ("B", "Borrow electronic books from home"), ("C", "Use the art room without booking")),
            ),
            (
                2, 1, "true_false_not_given",
                "Harbourview Library is open on Sundays.",
                ["False"],
                "The notice says the library is closed on Sundays.",
                (),
            ),
            (
                3, 1, "yes_no_not_given",
                "Library staff expect to extend Saturday opening hours next year.",
                ["Not Given"],
                "The notice gives current Saturday hours but says nothing about a future change.",
                (),
            ),
            (
                4, 1, "matching_headings",
                "Choose the best heading for paragraph B.",
                ["B"],
                "Paragraph B describes borrowing periods, renewals and digital books.",
                (("A", "Booking a room for a group"), ("B", "Borrowing and online access"), ("C", "Preparing the children's reading room")),
            ),
            (
                5, 1, "matching_information",
                "Which paragraph explains how far in advance an after-school group should book?",
                ["C"],
                "Paragraph C asks groups to email at least five working days in advance.",
                (("A", "Paragraph A"), ("B", "Paragraph B"), ("C", "Paragraph C")),
            ),
            (
                6, 2, "matching_features",
                "Who gives the safety induction to new volunteers?",
                ["C"],
                "Leon is identified as the safety lead and gives the induction.",
                (("A", "Mina"), ("B", "Saira"), ("C", "Leon")),
            ),
            (
                7, 2, "matching_sentence_endings",
                "When heavy rain is forecast, the volunteer shift",
                ["B"],
                "The shift moves indoors to the potting shed.",
                (("A", "is automatically cancelled."), ("B", "moves to the potting shed."), ("C", "starts earlier in the morning.")),
            ),
            (
                8, 2, "sentence_completion",
                "Mina distributes shared tools every ____.",
                ["Tuesday"],
                "The coordinator distributes tools every Tuesday.",
                (),
            ),
            (
                9, 2, "summary_completion",
                "Garden volunteers must wear closed-toe ____.",
                ["shoes"],
                "The notice requires closed-toe shoes.",
                (),
            ),
            (
                10, 2, "note_completion",
                "Sign-in: show your membership ____ at the shed.",
                ["card"],
                "Volunteers show their membership card when signing in.",
                (),
            ),
            (
                11, 3, "table_completion",
                "Basic bicycle tyre check fee: $____.",
                ["0", "0.00"],
                "A basic tyre check is free.",
                (),
            ),
            (
                12, 3, "flow_chart_completion",
                "Submit form → select a time → receive confirmation → arrive ____ minutes early.",
                ["10", "ten"],
                "Customers should arrive ten minutes early.",
                (),
            ),
            (
                13, 3, "diagram_label_completion",
                "Workshop map: the wall-mounted pump is at bay ____.",
                ["3"],
                "The passage locates the wall-mounted pump at bay 3.",
                (),
            ),
            (
                14, 3, "short_answer",
                "What telephone number reaches the reception desk?",
                ["604-555-0186", "604 555 0186", "6045550186"],
                "The reception desk telephone number is 604-555-0186.",
                (),
            ),
        ),
    },
)


def add_starter_tests(apps, schema_editor):
    ReadingTest = apps.get_model("reading", "ReadingTest")
    ReadingPassage = apps.get_model("reading", "ReadingPassage")
    ReadingQuestion = apps.get_model("reading", "ReadingQuestion")
    ReadingAnswerOption = apps.get_model("reading", "ReadingAnswerOption")
    database = schema_editor.connection.alias

    for starter in STARTER_TESTS:
        test = ReadingTest.objects.using(database).create(
            test_type=starter["test_type"],
            test_format="practice",
            title=starter["title"],
            slug=starter["slug"],
            description=starter["description"],
            duration_minutes=60,
            is_published=True,
        )
        passages = {}
        for number, title, paragraphs, instructions in starter["passages"]:
            passages[number] = ReadingPassage.objects.using(database).create(
                test=test,
                section_number=number,
                title=title,
                body="\n\n".join(paragraphs),
                instructions=instructions,
            )

        for number, passage_number, question_type, prompt, answers, explanation, options in starter["questions"]:
            question = ReadingQuestion.objects.using(database).create(
                test=test,
                passage=passages[passage_number],
                question_number=number,
                question_type=question_type,
                question_text=prompt,
                correct_answers=answers,
                explanation=explanation,
            )
            ReadingAnswerOption.objects.using(database).bulk_create(
                [
                    ReadingAnswerOption(
                        question=question,
                        label=label,
                        text=text,
                    )
                    for label, text in options
                ]
            )


def remove_unused_starter_tests(apps, schema_editor):
    ReadingTest = apps.get_model("reading", "ReadingTest")
    database = schema_editor.connection.alias
    ReadingTest.objects.using(database).filter(
        slug__in=[starter["slug"] for starter in STARTER_TESTS],
        attempts__isnull=True,
    ).delete()


class Migration(migrations.Migration):
    dependencies = [("reading", "0001_initial")]

    operations = [
        migrations.RunPython(add_starter_tests, remove_unused_starter_tests),
    ]
