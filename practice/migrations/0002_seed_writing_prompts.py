from django.db import migrations


PROMPTS = [
    {
        "slug": "city-commuting-line-graph",
        "category": "academic_line_graph",
        "title": "Commuting in Greyford",
        "prompt_text": (
            "The line graph shows the percentage of commuters in the fictional city "
            "of Greyford who travelled to work by car, bus, or bicycle between 2000 "
            "and 2020. Summarise the information by selecting and reporting the main "
            "features, and make comparisons where relevant."
        ),
        "supporting_info": (
            "Commuters travelling by mode (%):\n"
            "Year       Car    Bus    Bicycle\n"
            "2000        65     25       10\n"
            "2005        62     27       11\n"
            "2010        58     28       14\n"
            "2015        51     29       20\n"
            "2020        45     30       25"
        ),
        "time_limit_minutes": 20,
    },
    {
        "slug": "library-visitors-bar-chart",
        "category": "academic_bar_chart",
        "title": "Weekly visitors to four libraries",
        "prompt_text": (
            "The bar chart compares the average number of visitors to four public "
            "libraries in one city in 2015 and 2025. Summarise the information by "
            "selecting and reporting the main features, and make comparisons where relevant."
        ),
        "supporting_info": (
            "Average visitors per week:\n"
            "Library          2015      2025\n"
            "Central          4,200     5,600\n"
            "North            2,800     3,100\n"
            "Riverside        3,500     3,000\n"
            "West             1,900     2,700"
        ),
        "time_limit_minutes": 20,
    },
    {
        "slug": "household-waste-pie-chart",
        "category": "academic_pie_chart",
        "title": "Household waste in 2010 and 2020",
        "prompt_text": (
            "The pie charts show the proportions of five types of household waste "
            "in a town in 2010 and 2020. Summarise the information by selecting and "
            "reporting the main features, and make comparisons where relevant."
        ),
        "supporting_info": (
            "Share of household waste (%):\n"
            "Material          2010      2020\n"
            "Food                35        25\n"
            "Paper               25        20\n"
            "Plastic             15        25\n"
            "Glass               15        18\n"
            "Other               10        12"
        ),
        "time_limit_minutes": 20,
    },
    {
        "slug": "university-enrolment-table",
        "category": "academic_table",
        "title": "International students at three universities",
        "prompt_text": (
            "The table gives the number of international students enrolled at three "
            "universities in 2012, 2017, and 2022. Summarise the information by "
            "selecting and reporting the main features, and make comparisons where relevant."
        ),
        "supporting_info": (
            "International student enrolment:\n"
            "University       2012      2017      2022\n"
            "East              1,200     1,650     2,100\n"
            "Central           1,800     1,900     2,050\n"
            "West                900     1,300     1,750"
        ),
        "time_limit_minutes": 20,
    },
    {
        "slug": "riverside-park-map",
        "category": "academic_map",
        "title": "Changes to Riverside Park",
        "prompt_text": (
            "The maps show Riverside Park as it was in 2005 and how it looks today. "
            "Summarise the information by selecting and reporting the main features, "
            "and make comparisons where relevant."
        ),
        "supporting_info": (
            "In 2005, the park had a central pond, a wooded area in the north, and "
            "a footpath running along the river. Today, the pond has been replaced "
            "by a café and a visitor centre. The northern woodland remains, while a "
            "children's play area and a car park have been added in the east. The "
            "river path and the park entrance in the south are unchanged."
        ),
        "time_limit_minutes": 20,
    },
    {
        "slug": "glass-recycling-process",
        "category": "academic_process",
        "title": "How glass bottles are recycled",
        "prompt_text": (
            "The diagram illustrates the stages involved in recycling glass bottles. "
            "Summarise the information by selecting and reporting the main features."
        ),
        "supporting_info": (
            "The process has six stages: used bottles are collected at recycling "
            "points; they are transported to a processing plant; bottles are sorted "
            "by colour; they are washed and crushed into small pieces; the pieces are "
            "melted and moulded into new bottles; the finished bottles are delivered "
            "to shops."
        ),
        "time_limit_minutes": 20,
    },
    {
        "slug": "formal-letter-street-light",
        "category": "general_formal_letter",
        "title": "Report a broken street light",
        "prompt_text": (
            "A street light near your home has not been working for several weeks. "
            "Write a letter to the local council. In your letter:\n"
            "- explain where the light is and how long it has been broken;\n"
            "- describe how this affects local residents;\n"
            "- say what you would like the council to do."
        ),
        "supporting_info": "Write at least 150 words. Use an appropriate formal tone.",
        "time_limit_minutes": 20,
    },
    {
        "slug": "semi-formal-letter-course-enquiry",
        "category": "general_semi_formal_letter",
        "title": "Ask your course tutor for advice",
        "prompt_text": (
            "You are taking a course and would like some advice from your tutor "
            "about an assignment. Write a letter to your tutor. In your letter:\n"
            "- explain which part of the assignment you are finding difficult;\n"
            "- describe what you have tried so far;\n"
            "- ask for a suitable time to discuss it."
        ),
        "supporting_info": "Write at least 150 words. Use a polite, semi-formal tone.",
        "time_limit_minutes": 20,
    },
    {
        "slug": "informal-letter-family-visit",
        "category": "general_informal_letter",
        "title": "Invite a friend to visit",
        "prompt_text": (
            "A friend who lives in another city is planning to visit you. Write a "
            "letter to your friend. In your letter:\n"
            "- suggest a good time for the visit;\n"
            "- describe some things you could do together;\n"
            "- explain what your friend should bring."
        ),
        "supporting_info": "Write at least 150 words. Use a friendly, informal tone.",
        "time_limit_minutes": 20,
    },
    {
        "slug": "opinion-essay-public-transport",
        "category": "task_2_opinion",
        "title": "Should public transport be free?",
        "prompt_text": (
            "Some people think public transport should be free for everyone. To what "
            "extent do you agree or disagree?"
        ),
        "supporting_info": "Write at least 250 words. Give reasons for your answer and include relevant examples.",
        "time_limit_minutes": 40,
    },
    {
        "slug": "discussion-essay-remote-work",
        "category": "task_2_discussion",
        "title": "Working from home or the workplace",
        "prompt_text": (
            "Some people prefer to work from home, while others believe it is better "
            "to work in a workplace with colleagues. Discuss both these views and "
            "give your own opinion."
        ),
        "supporting_info": "Write at least 250 words. Discuss both views and support your opinion.",
        "time_limit_minutes": 40,
    },
    {
        "slug": "advantages-disadvantages-online-learning",
        "category": "task_2_advantages_disadvantages",
        "title": "Online learning for university students",
        "prompt_text": (
            "More university students are choosing to study online rather than attend "
            "classes on campus. Do the advantages of this development outweigh the "
            "disadvantages?"
        ),
        "supporting_info": "Write at least 250 words. Explain both advantages and disadvantages before giving your view.",
        "time_limit_minutes": 40,
    },
    {
        "slug": "problem-solution-food-waste",
        "category": "task_2_problem_solution",
        "title": "Reducing food waste in cities",
        "prompt_text": (
            "Large amounts of food are wasted in many cities. What problems does "
            "this cause, and what measures could be taken to reduce this waste?"
        ),
        "supporting_info": "Write at least 250 words. Explain the problems and suggest practical solutions.",
        "time_limit_minutes": 40,
    },
    {
        "slug": "two-part-question-public-parks",
        "category": "task_2_two_part_question",
        "title": "The role of public parks",
        "prompt_text": (
            "Many cities are creating more public parks and green spaces. Why are "
            "these places important for people who live in cities? What can local "
            "governments do to encourage more people to use them?"
        ),
        "supporting_info": "Write at least 250 words. Answer both questions and support your ideas.",
        "time_limit_minutes": 40,
    },
]


def seed_prompts(apps, schema_editor):
    WritingPrompt = apps.get_model("practice", "WritingPrompt")
    WritingPrompt.objects.bulk_create(
        [WritingPrompt(**prompt) for prompt in PROMPTS]
    )


def remove_seeded_prompts(apps, schema_editor):
    WritingPrompt = apps.get_model("practice", "WritingPrompt")
    WritingPrompt.objects.filter(slug__in=[prompt["slug"] for prompt in PROMPTS]).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("practice", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_prompts, remove_seeded_prompts),
    ]
