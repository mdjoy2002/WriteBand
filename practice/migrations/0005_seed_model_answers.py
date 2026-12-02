from django.db import migrations


MODEL_ANSWERS = [
    {
        "slug": "city-commuting-line-graph",
        "model_answer": """The line graph compares the proportions of commuters in Greyford who travelled by car, bus or bicycle from 2000 to 2020.

Overall, the car remained the most popular mode throughout the period, although its share fell steadily. By contrast, cycling became considerably more common, while bus use increased only modestly.

In 2000, almost two thirds of commuters travelled by car, at 65%. This figure then declined at every interval, reaching 58% in 2010 and 45% by 2020. Despite this fall, cars were still the leading mode at the end of the period.

The other two forms of transport followed upward trends. The proportion travelling by bus rose gradually from 25% in 2000 to 30% in 2020. Cycling started at just 10%, the lowest figure shown, but its share climbed to 14% in 2010 before reaching 25% at the end. Consequently, the gap between car and bicycle use narrowed from 55 percentage points to 20 points. By 2020, bus travel and cycling were relatively close, at 30% and 25% respectively.""",
        "vocabulary_explanations": [
            {
                "word": "accounting for",
                "meaning": "মোটের মধ্যে কোনো অংশের হার বোঝায়",
                "example": "Cycling accounted for 25% of commuters in 2020.",
            },
            {
                "word": "declined steadily",
                "meaning": "ধীরে ধীরে এবং ধারাবাহিকভাবে কমেছে",
                "example": "The proportion travelling by car declined steadily.",
            },
            {
                "word": "percentage points",
                "meaning": "দুটি শতাংশের সরাসরি ব্যবধান",
                "example": "The gap narrowed by 35 percentage points.",
            },
        ],
        "sentence_structures": [
            {
                "pattern": "Overall, A..., although B...",
                "example": "Overall, cars remained the most popular, although their share fell.",
                "explanation": "সার্বিক প্রবণতা ও তার বিপরীত দিক একই বাক্যে সংক্ষেপে দেখায়।",
            },
            {
                "pattern": "Despite + noun phrase, main clause",
                "example": "Despite this fall, cars were still the leading mode.",
                "explanation": "একটি পরিবর্তন সত্ত্বেও কী সত্য ছিল তা বোঝায়।",
            },
        ],
    },
    {
        "slug": "library-visitors-bar-chart",
        "model_answer": """The bar chart compares the average weekly visitor numbers at four public libraries in 2015 and 2025.

Overall, Central Library attracted the most visitors in both years and recorded the largest absolute increase. Visitor numbers also rose at North and West libraries, whereas Riverside was the only location to experience a decline.

Central Library received an average of 4,200 visitors per week in 2015. This figure increased by 1,400 over the following decade to 5,600, making it clearly the busiest library in 2025. North Library saw a more modest rise, from 2,800 to 3,100 visitors weekly.

The pattern at West Library was also upward: its weekly average grew from 1,900 in 2015, the lowest figure on the chart, to 2,700 in 2025. Although this remained below the totals for North and Central, the increase was substantial in proportional terms. In contrast, Riverside Library's visitor count fell from 3,500 to 3,000. It therefore moved from second place in 2015 to third in 2025, just below North. Overall, the four libraries showed different rates of change, but Central's lead became more pronounced.""",
        "vocabulary_explanations": [
            {
                "word": "absolute increase",
                "meaning": "মূল সংখ্যায় মোট যতটা বৃদ্ধি",
                "example": "Central recorded the largest absolute increase.",
            },
            {
                "word": "a more modest rise",
                "meaning": "তুলনামূলকভাবে কম বা মাঝারি বৃদ্ধি",
                "example": "North Library saw a more modest rise.",
            },
            {
                "word": "in proportional terms",
                "meaning": "শুরুর সংখ্যার তুলনায় অনুপাত হিসেবে",
                "example": "The increase was substantial in proportional terms.",
            },
        ],
        "sentence_structures": [
            {
                "pattern": "whereas + contrasting clause",
                "example": "North and West increased, whereas Riverside declined.",
                "explanation": "দুটি ভিন্ন প্রবণতা স্পষ্টভাবে তুলনা করে।",
            },
            {
                "pattern": "Although + contrast, main clause",
                "example": "Although West remained smaller, its increase was substantial.",
                "explanation": "সীমাবদ্ধতা উল্লেখ করেও গুরুত্বপূর্ণ দিক তুলে ধরে।",
            },
        ],
    },
    {
        "slug": "household-waste-pie-chart",
        "model_answer": """The pie charts show how household waste in a town was distributed among five materials in 2010 and 2020.

Overall, food was the largest component in 2010, while food and plastic shared the top position ten years later. The most notable changes were a fall in the proportion of food waste and an equal rise in plastic.

In 2010, food made up 35% of household waste, the highest share, followed by paper at 25%. Plastic and glass each accounted for 15%, whereas the remaining 10% was classified as other waste. By 2020, the food proportion had fallen by ten percentage points to 25%. Paper also declined, from a quarter to one fifth of the total.

Plastic followed the opposite pattern, rising from 15% to 25% and matching food as the largest category in 2020. Glass increased slightly, from 15% to 18%, while other waste edged up from 10% to 12%. Taken together, the figures indicate a shift away from food and paper towards plastic and, to a lesser extent, glass. Nevertheless, the five categories continued to make up the whole of the town's household waste in both years.""",
        "vocabulary_explanations": [
            {
                "word": "made up",
                "meaning": "মোটের কত অংশ গঠন করেছে",
                "example": "Food made up 35% of household waste.",
            },
            {
                "word": "edged up",
                "meaning": "সামান্য বৃদ্ধি পেয়েছে",
                "example": "Other waste edged up from 10% to 12%.",
            },
            {
                "word": "a shift away from",
                "meaning": "কোনো অংশ থেকে অন্যদিকে পরিবর্তনের প্রবণতা",
                "example": "The figures indicate a shift away from food and paper.",
            },
        ],
        "sentence_structures": [
            {
                "pattern": "while + contrasting clause",
                "example": "Food was largest in 2010, while food and plastic shared the lead in 2020.",
                "explanation": "দুই সময়ের অবস্থার বৈপরীত্য সংক্ষেপে দেখায়।",
            },
            {
                "pattern": "Taken together, the figures indicate...",
                "example": "Taken together, the figures indicate a shift towards plastic.",
                "explanation": "বিচ্ছিন্ন তথ্যের বদলে সামগ্রিক অর্থ তুলে ধরে।",
            },
        ],
    },
    {
        "slug": "university-enrolment-table",
        "model_answer": """The table presents international student enrolment at East, Central and West universities in 2012, 2017 and 2022.

Overall, enrolment increased at all three institutions. East University recorded the strongest total growth and had the highest number by 2022, although Central had started with the largest intake.

In 2012, Central enrolled 1,800 international students, twice the 900 recorded at West and 600 more than East. East's total then rose to 1,650 in 2017 and continued upwards to 2,100 in 2022. This was an overall increase of 900 students, the greatest rise among the three universities.

West also experienced substantial growth. Its enrolment climbed from 900 in 2012 to 1,300 five years later, before reaching 1,750 in 2022. Central, by comparison, grew much more gradually: its figure edged up from 1,800 to 1,900 between 2012 and 2017, then reached 2,050 in the final year. By 2022, East had narrowly overtaken Central, with only 50 more students. The figures therefore show expansion across the board, but at notably different rates.""",
        "vocabulary_explanations": [
            {
                "word": "enrolment",
                "meaning": "কোনো প্রতিষ্ঠানে ভর্তি হওয়া শিক্ষার্থীর সংখ্যা",
                "example": "International student enrolment increased at all three universities.",
            },
            {
                "word": "edged up",
                "meaning": "অল্প পরিমাণে বেড়েছে",
                "example": "Central's figure edged up from 1,800 to 1,900.",
            },
            {
                "word": "overtaken",
                "meaning": "সংখ্যায় বা অবস্থানে ছাড়িয়ে গেছে",
                "example": "East narrowly overtook Central in 2022.",
            },
        ],
        "sentence_structures": [
            {
                "pattern": "although + earlier contrast, main clause",
                "example": "Although Central started highest, East finished in first place.",
                "explanation": "শুরু ও শেষের অবস্থানের পরিবর্তন দেখায়।",
            },
            {
                "pattern": "by comparison",
                "example": "West grew substantially; Central, by comparison, rose gradually.",
                "explanation": "তুলনামূলক তথ্যকে পরিষ্কারভাবে আলাদা করে।",
            },
        ],
    },
    {
        "slug": "riverside-park-map",
        "model_answer": """The maps compare Riverside Park in 2005 with its present layout.

Overall, the park has been modernised with visitor facilities and a play area. However, the northern woodland, the riverside footpath and the southern entrance have been retained, while the central pond has been removed.

In 2005, a pond occupied the centre of the park, with woodland to the north. A footpath followed the river, and visitors entered from the south. The current plan shows that the pond has been replaced by a cafe and a visitor centre, providing amenities in the central area.

Several other additions have changed how the park is used. A children's play area and a car park have been built in the east, giving families a recreational facility and providing vehicle access. In contrast, the wooded area in the north remains in place. The riverside path also continues to run along the river, and the entrance in the south is unchanged. Thus, the park now offers more services for visitors, while preserving some of its original natural and access features.""",
        "vocabulary_explanations": [
            {
                "word": "has been modernised",
                "meaning": "আধুনিক সুবিধা যোগ করে উন্নত করা হয়েছে",
                "example": "The park has been modernised with visitor facilities.",
            },
            {
                "word": "retained",
                "meaning": "আগের মতোই রাখা হয়েছে",
                "example": "The northern woodland has been retained.",
            },
            {
                "word": "in contrast",
                "meaning": "বিপরীত তথ্য বা অবস্থা দেখাতে ব্যবহৃত",
                "example": "In contrast, the woodland remains in place.",
            },
        ],
        "sentence_structures": [
            {
                "pattern": "has been replaced by",
                "example": "The central pond has been replaced by a cafe.",
                "explanation": "মানচিত্রে পুরোনো স্থানের পরিবর্তে নতুন কিছু আসা বোঝায়।",
            },
            {
                "pattern": "while + -ing / clause",
                "example": "The park offers new services while preserving natural features.",
                "explanation": "একই সময়ে পরিবর্তন ও ধারাবাহিকতা তুলে ধরে।",
            },
        ],
    },
    {
        "slug": "glass-recycling-process",
        "model_answer": """The diagram illustrates how used glass bottles are recycled and returned to shops.

Overall, it is a six-stage, cyclical process that begins with the collection of discarded bottles and ends with new bottles being delivered for sale. The central stages involve sorting, cleaning and reshaping the glass.

First, used bottles are placed at recycling points and collected. They are then transported to a processing plant, where they are sorted according to colour. After sorting, the bottles are washed to remove any residue. The clean glass is subsequently crushed into small pieces.

In the next stage, these pieces are melted. The molten glass is then moulded into new bottles. Once the newly formed bottles are ready, they are delivered to shops, where they can be purchased and used. After use, the bottles may be returned to recycling points, allowing the process to begin again. Thus, the diagram shows how discarded containers pass through a sequence of preparation and manufacturing stages before re-entering the supply chain.""",
        "vocabulary_explanations": [
            {
                "word": "discarded",
                "meaning": "ব্যবহারের পর ফেলে দেওয়া",
                "example": "The process begins with the collection of discarded bottles.",
            },
            {
                "word": "molten",
                "meaning": "তাপে গলে তরল অবস্থায় থাকা",
                "example": "The molten glass is moulded into new bottles.",
            },
            {
                "word": "subsequently",
                "meaning": "এরপর বা পরবর্তী ধাপে",
                "example": "The glass is subsequently crushed into small pieces.",
            },
        ],
        "sentence_structures": [
            {
                "pattern": "where + stage detail",
                "example": "They reach a processing plant, where they are sorted by colour.",
                "explanation": "একটি ধাপের স্থান বা সেখানে কী হয় তা যোগ করে।",
            },
            {
                "pattern": "Once + event, main clause",
                "example": "Once the bottles are ready, they are delivered to shops.",
                "explanation": "একটি কাজ শেষ হলে পরের ধাপ কী তা দেখায়।",
            },
        ],
    },
    {
        "slug": "formal-letter-street-light",
        "model_answer": """Dear Sir or Madam,

I am writing to report a street light that has been out of order for several weeks. It is located on Oak Street, beside the pedestrian crossing near the entrance to Riverside Estate.

The lack of lighting has become a concern for people who use this road after dark. The crossing is difficult to see, and residents walking home in the evening have to rely on the light from passing vehicles. This is particularly worrying for older people and families with children. Poor visibility may also increase the risk of accidents, as drivers could fail to notice pedestrians in time.

I would be grateful if the council could arrange an inspection and repair the lamp as soon as possible. If a replacement part is needed, please let residents know how long the work is expected to take. In the meantime, temporary warning signs near the crossing would help make road users aware of the problem.

Thank you for your attention to this matter. I look forward to hearing from you.

Yours faithfully,

A concerned resident""",
        "vocabulary_explanations": [
            {
                "word": "out of order",
                "meaning": "যন্ত্র বা সরঞ্জাম কাজ করছে না",
                "example": "The street light has been out of order for several weeks.",
            },
            {
                "word": "poor visibility",
                "meaning": "কম আলো বা বাধার কারণে স্পষ্টভাবে দেখতে অসুবিধা",
                "example": "Poor visibility may increase the risk of accidents.",
            },
            {
                "word": "I would be grateful if...",
                "meaning": "ভদ্রভাবে অনুরোধ করার আনুষ্ঠানিক বাক্যাংশ",
                "example": "I would be grateful if the council could repair the lamp.",
            },
        ],
        "sentence_structures": [
            {
                "pattern": "I am writing to + verb",
                "example": "I am writing to report a street light that is not working.",
                "explanation": "আনুষ্ঠানিক চিঠির উদ্দেশ্য শুরুতেই স্পষ্ট করে।",
            },
            {
                "pattern": "I would be grateful if + subject + could...",
                "example": "I would be grateful if the council could inspect the lamp.",
                "explanation": "সরাসরি আদেশ না দিয়ে সম্মানজনক অনুরোধ জানায়।",
            },
        ],
    },
    {
        "slug": "semi-formal-letter-course-enquiry",
        "model_answer": """Dear Dr Ahmed,

I am writing to ask for your advice about the research section of the assignment due next month. I understand the topic, but I am finding it difficult to decide which sources are reliable enough to support my argument.

So far, I have read the articles listed in the course guide and made a preliminary outline. I have also compared two sources, but they reach different conclusions, and I am unsure how to discuss this disagreement without making my essay unfocused. I would particularly appreciate some guidance on selecting evidence and organising the relevant paragraphs.

Would you have time to meet with me for about fifteen minutes sometime this week? I am available after 2 p.m. on Tuesday and Thursday, although I would be happy to fit around your schedule. If a meeting is not convenient, I could send you my outline by email and receive brief comments instead.

Thank you for your help. I look forward to hearing from you.

Best regards,

Samira""",
        "vocabulary_explanations": [
            {
                "word": "preliminary outline",
                "meaning": "লেখার প্রাথমিক পরিকল্পনা",
                "example": "I have made a preliminary outline for the assignment.",
            },
            {
                "word": "reliable sources",
                "meaning": "বিশ্বাসযোগ্য তথ্যসূত্র",
                "example": "I am unsure which sources are reliable enough.",
            },
            {
                "word": "fit around your schedule",
                "meaning": "অন্য ব্যক্তির সময়ের সঙ্গে নিজের সময় মিলিয়ে নেওয়া",
                "example": "I would be happy to fit around your schedule.",
            },
        ],
        "sentence_structures": [
            {
                "pattern": "I am writing to ask for + noun",
                "example": "I am writing to ask for your advice about my assignment.",
                "explanation": "চিঠির উদ্দেশ্য ভদ্রভাবে জানায়।",
            },
            {
                "pattern": "Would you have time to + verb...?",
                "example": "Would you have time to meet with me this week?",
                "explanation": "আধা-আনুষ্ঠানিক পরিবেশে নম্রভাবে সময় চায়।",
            },
        ],
    },
    {
        "slug": "informal-letter-family-visit",
        "model_answer": """Hi Alex,

It was great to hear that you are planning to come to my city. You should visit during the first weekend of June, when the weather is usually mild and the riverside market is open. If those dates do not work for you, let me know and we can choose another weekend.

There will be plenty for us to do. We could start with a walk through the old town, then try some local food at the market. On Sunday, I would love to take you to the botanical gardens; they are quiet in the morning and have a lovely cafe beside the lake. We could also catch a film if it rains.

You do not need to bring much. Comfortable walking shoes would be useful, and perhaps a light jacket for the evening. I have a spare towel and can lend you an umbrella, so leave those at home. Just bring any medication you need and your camera if you want to take photos.

I am really looking forward to seeing you. Send me your travel details when you book your ticket!

Take care,

Mina""",
        "vocabulary_explanations": [
            {
                "word": "mild",
                "meaning": "আরামদায়ক, খুব গরম বা ঠান্ডা নয়",
                "example": "The weather is usually mild in early June.",
            },
            {
                "word": "plenty for us to do",
                "meaning": "করার মতো অনেক কিছু আছে",
                "example": "There will be plenty for us to do.",
            },
            {
                "word": "looking forward to",
                "meaning": "আগ্রহ নিয়ে অপেক্ষা করা",
                "example": "I am looking forward to seeing you.",
            },
        ],
        "sentence_structures": [
            {
                "pattern": "If + condition, let me know...",
                "example": "If those dates do not work for you, let me know.",
                "explanation": "বন্ধুত্বপূর্ণভাবে বিকল্পের সুযোগ রাখে।",
            },
            {
                "pattern": "You do not need to..., but...",
                "example": "You do not need to bring much, but walking shoes would help.",
                "explanation": "পরামর্শকে স্বাভাবিক ও চাপহীন রাখে।",
            },
        ],
    },
    {
        "slug": "opinion-essay-public-transport",
        "model_answer": """Some people argue that public transport should be free for all passengers. Although removing fares could make travel more accessible, I disagree with making every service completely free because the cost would be substantial and targeted support would be fairer.

Free travel could bring clear social benefits. People on low incomes would find it easier to reach workplaces, schools and medical appointments, while a rise in passenger numbers might reduce the use of private cars. This could ease congestion and improve air quality, particularly in busy city centres. However, these benefits depend on services being frequent and reliable; a free but overcrowded system would not persuade many drivers to leave their cars at home.

The main difficulty is how to fund the policy. Transport networks require continuous spending on staff, maintenance, vehicles and extensions. If fare revenue disappeared, governments would have to replace it through higher taxes or cuts to other public services. Moreover, a universal subsidy would also benefit wealthy passengers who can comfortably afford a ticket. In my view, public money would be better directed towards reduced fares for students, older people and low-income households.

A practical compromise would be to keep ordinary fares affordable while offering free or heavily discounted travel to groups that need it most. Cities could also provide free journeys on selected routes or at off-peak times, then assess whether these schemes reduce car use. The savings could be used to improve service frequency and connections.

In conclusion, free public transport may improve access and help the environment, but making it free for everyone is not the most sustainable solution. Targeted discounts combined with better services would achieve these aims more fairly.""",
        "vocabulary_explanations": [
            {
                "word": "targeted support",
                "meaning": "যাদের বেশি প্রয়োজন তাদের জন্য নির্দিষ্ট সহায়তা",
                "example": "Targeted support would be fairer than universal free fares.",
            },
            {
                "word": "fare revenue",
                "meaning": "যাত্রীদের টিকিট থেকে পাওয়া আয়",
                "example": "Governments would have to replace the lost fare revenue.",
            },
            {
                "word": "a practical compromise",
                "meaning": "বাস্তবসম্মত মধ্যপন্থা",
                "example": "A practical compromise is to keep fares affordable.",
            },
        ],
        "sentence_structures": [
            {
                "pattern": "Although + concession, main position",
                "example": "Although free travel improves access, I oppose universal free fares.",
                "explanation": "বিপরীত যুক্তি স্বীকার করেও নিজের অবস্থান স্পষ্ট করে।",
            },
            {
                "pattern": "If + condition, would + verb",
                "example": "If fare revenue disappeared, governments would need new funding.",
                "explanation": "সম্ভাব্য ফলাফল যুক্তিসহ দেখায়।",
            },
        ],
    },
    {
        "slug": "discussion-essay-remote-work",
        "model_answer": """People differ over whether working from home or from a shared workplace is preferable. Remote work offers flexibility and saves commuting time, whereas an office can make collaboration and separation between work and home easier. In my view, a hybrid arrangement is generally the most effective.

Those who favour working from home often point to the time and money saved by avoiding a daily journey. Employees can organise focused tasks around their most productive hours, and companies may recruit people who live far from the office. This arrangement can also reduce traffic, particularly when large numbers of staff work remotely several days a week. For people with caring responsibilities or mobility difficulties, the flexibility may be especially valuable.

Nevertheless, a workplace provides benefits that are difficult to reproduce online. Colleagues can discuss problems quickly, learn from one another and build trust through regular contact. New employees may find it easier to understand expectations when they can observe experienced staff. In addition, working in a designated office helps some people maintain a clear boundary between professional duties and family life.

Neither setting is ideal for every task or employee. Long periods at home can feel isolating, while commuting every day can waste time and restrict access to jobs. A hybrid system can combine the advantages: teams might meet in person for planning, mentoring and collaborative projects, while employees complete independent work remotely. Employers should agree clear schedules so that office days are genuinely useful rather than compulsory attendance without a purpose.

In conclusion, home working offers flexibility, while shared workplaces support interaction and learning. A well-organised hybrid approach is preferable because it allows employees and employers to choose the setting that best suits each task.""",
        "vocabulary_explanations": [
            {
                "word": "hybrid arrangement",
                "meaning": "বাড়ি ও কর্মস্থল—দুই জায়গায় কাজের সমন্বয়",
                "example": "A hybrid arrangement is generally the most effective.",
            },
            {
                "word": "designated office",
                "meaning": "কাজের জন্য নির্দিষ্ট কর্মস্থল",
                "example": "A designated office helps maintain a boundary.",
            },
            {
                "word": "compulsory attendance",
                "meaning": "বাধ্যতামূলক উপস্থিতি",
                "example": "Office days should not be compulsory attendance without purpose.",
            },
        ],
        "sentence_structures": [
            {
                "pattern": "whereas + contrasting clause",
                "example": "Home work offers flexibility, whereas offices support interaction.",
                "explanation": "দুটি দৃষ্টিভঙ্গি ভারসাম্য রেখে তুলনা করে।",
            },
            {
                "pattern": "so that + subject + can...",
                "example": "Teams should plan office days so that they can collaborate.",
                "explanation": "কোনো প্রস্তাবের উদ্দেশ্য পরিষ্কার করে।",
            },
        ],
    },
    {
        "slug": "advantages-disadvantages-online-learning",
        "model_answer": """More university students are choosing online courses instead of attending classes on campus. Although this change can reduce face-to-face interaction, I believe its advantages outweigh its disadvantages when courses are designed carefully.

The main benefit is flexibility. Students can attend lectures from different locations and often review recorded lessons at a convenient time. This is particularly useful for those who work part-time, have family responsibilities or live far from a university. Online study can also widen access to specialist courses that may not be available locally. In addition, universities can use digital resources to provide updated materials without requiring every learner to travel to a classroom.

However, online learning presents real challenges. Students may feel isolated when discussion is limited to written messages, and it can be harder for teachers to notice when someone is confused. Practical subjects that require laboratories, equipment or supervised practice are also difficult to teach entirely online. Finally, learners without a reliable internet connection or a quiet place to study may be disadvantaged rather than included.

These drawbacks are significant, but they can be reduced through thoughtful planning. Teachers can schedule live seminars, provide prompt feedback and create small online groups so that students interact regularly. Courses involving practical work can combine digital lessons with occasional campus sessions. Universities should also offer loan devices or access to study spaces for students who lack suitable equipment at home.

Overall, online learning offers greater flexibility and access, while its weaknesses mainly concern interaction and practical teaching. With support and a blended approach where necessary, the benefits for university students are greater than the disadvantages.""",
        "vocabulary_explanations": [
            {
                "word": "widen access",
                "meaning": "আরও বেশি মানুষের অংশগ্রহণের সুযোগ বাড়ানো",
                "example": "Online study can widen access to specialist courses.",
            },
            {
                "word": "disadvantaged",
                "meaning": "অন্যদের তুলনায় অসুবিধায় পড়া",
                "example": "Students without reliable internet may be disadvantaged.",
            },
            {
                "word": "thoughtful planning",
                "meaning": "ভেবে-চিন্তে করা পরিকল্পনা",
                "example": "These drawbacks can be reduced through thoughtful planning.",
            },
        ],
        "sentence_structures": [
            {
                "pattern": "Although + drawback, position",
                "example": "Although online learning reduces interaction, its benefits are greater.",
                "explanation": "অসুবিধা স্বীকার করে নিজের মূল্যায়ন দেয়।",
            },
            {
                "pattern": "These drawbacks can be reduced by...",
                "example": "These drawbacks can be reduced by scheduling live seminars.",
                "explanation": "সমস্যার পর সরাসরি সমাধানের পথ দেখায়।",
            },
        ],
    },
    {
        "slug": "problem-solution-food-waste",
        "model_answer": """Large quantities of food are discarded in many cities, creating environmental and social problems. This waste is caused by decisions made across the supply chain, but better planning and redistribution can reduce it substantially.

One major consequence is the unnecessary use of resources. Food that is never eaten has still required land, water, energy and labour to produce and transport. When it is sent to landfill, it decomposes and releases greenhouse gases, adding to the environmental impact. Food waste also has a human cost: edible products are thrown away even while some residents struggle to afford nutritious meals. In addition, businesses and households lose money by buying more than they can use.

Several practical measures could address the problem. Supermarkets and restaurants should monitor demand more accurately, offer smaller portions and discount products that are close to their use-by date. Local authorities can support food banks by making it easier for businesses to donate safe surplus food. Clear public information would help households plan meals, store food properly and understand date labels. Finally, separate collection of unavoidable scraps for composting or energy production would keep organic material out of landfill.

Responsibility should be shared rather than placed only on consumers. Cities can set waste-reduction targets and publish information about progress, while businesses can track discarded stock and adjust orders. These steps would make prevention part of everyday operations, not simply a response to excess food at the end of the day.

In conclusion, urban food waste wastes valuable resources, increases emissions and sits uneasily alongside food insecurity. Better purchasing and stock management, donation schemes and public education can reduce the amount that is discarded.""",
        "vocabulary_explanations": [
            {
                "word": "supply chain",
                "meaning": "উৎপাদন থেকে ক্রেতার কাছে পৌঁছানো পর্যন্ত ধাপসমূহ",
                "example": "Food waste is caused by decisions across the supply chain.",
            },
            {
                "word": "surplus food",
                "meaning": "চাহিদার অতিরিক্ত কিন্তু খাওয়ার উপযোগী খাবার",
                "example": "Businesses can donate safe surplus food.",
            },
            {
                "word": "food insecurity",
                "meaning": "নিয়মিত পর্যাপ্ত ও পুষ্টিকর খাবার না পাওয়ার অবস্থা",
                "example": "Food waste sits uneasily alongside food insecurity.",
            },
        ],
        "sentence_structures": [
            {
                "pattern": "When + event, result",
                "example": "When food reaches landfill, it releases greenhouse gases.",
                "explanation": "কারণ ঘটলে তার ফল কী হয় তা দেখায়।",
            },
            {
                "pattern": "not simply..., but...",
                "example": "Prevention should be routine, not simply a response to excess.",
                "explanation": "কোনো ধারণার গুরুত্ব জোর দিয়ে বোঝায়।",
            },
        ],
    },
    {
        "slug": "two-part-question-public-parks",
        "model_answer": """Public parks and green spaces are important in cities because they provide environmental, health and social benefits. Local governments can encourage their use by making them safe, accessible and relevant to residents' needs.

First, parks offer urban residents a place to exercise and relax without having to travel far or pay an entrance fee. Walking paths, sports areas and open lawns make physical activity easier, while trees and plants provide shade and soften the effects of heat and traffic pollution. Parks also support mental wellbeing: time outdoors can offer a break from crowded streets and busy routines. In addition, these spaces bring people together. Families can meet, children can play and neighbours from different backgrounds can share public facilities.

Local authorities can increase use by designing parks for a wide range of people. Well-lit paths, accessible entrances, clean toilets and drinking water would make visits more comfortable, particularly for older people and visitors with disabilities. Playgrounds and sports facilities can attract children and young adults, while quiet seating areas may appeal to others. Governments should consult residents before making changes so that facilities reflect local interests rather than assumptions.

Safety and maintenance are equally important. Regular cleaning, prompt repairs and visible staff can help visitors feel welcome. Authorities could organise community events, outdoor exercise sessions or gardening programmes to introduce residents to nearby parks. Good public transport and safe walking routes would also make it easier for people without cars to reach them.

In conclusion, parks improve health, provide contact with nature and strengthen community life. By maintaining them well, providing inclusive facilities and involving residents in decisions, local governments can make green spaces more attractive and widely used.""",
        "vocabulary_explanations": [
            {
                "word": "urban residents",
                "meaning": "শহরে বসবাসকারী মানুষ",
                "example": "Parks offer urban residents a place to exercise.",
            },
            {
                "word": "accessible entrances",
                "meaning": "সব মানুষের, বিশেষ করে চলাচলে অসুবিধা আছে এমন মানুষের উপযোগী প্রবেশপথ",
                "example": "Accessible entrances make parks easier to visit.",
            },
            {
                "word": "reflect local interests",
                "meaning": "স্থানীয় মানুষের প্রয়োজন ও পছন্দের সঙ্গে সামঞ্জস্য রাখা",
                "example": "Facilities should reflect local interests.",
            },
        ],
        "sentence_structures": [
            {
                "pattern": "because + reason",
                "example": "Parks matter because they provide health and social benefits.",
                "explanation": "প্রথম প্রশ্নের উত্তরে কারণ স্পষ্ট করে।",
            },
            {
                "pattern": "By + verb-ing, subject can...",
                "example": "By maintaining parks well, councils can encourage more visits.",
                "explanation": "কোনো পদক্ষেপের মাধ্যমে কী ফল পাওয়া যায় তা দেখায়।",
            },
        ],
    },
]


def seed_model_answers(apps, schema_editor):
    WritingPrompt = apps.get_model("practice", "WritingPrompt")
    for answer in MODEL_ANSWERS:
        WritingPrompt.objects.filter(slug=answer["slug"]).update(
            model_answer=answer["model_answer"],
            vocabulary_explanations=answer["vocabulary_explanations"],
            sentence_structures=answer["sentence_structures"],
        )


class Migration(migrations.Migration):
    dependencies = [
        ("practice", "0004_add_model_answer_fields"),
    ]

    operations = [
        migrations.RunPython(seed_model_answers, migrations.RunPython.noop),
    ]
