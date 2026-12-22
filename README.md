# Abdul Wasay · AI & Machine Learning Internship

**Inquisitors Society** · Lahore, Pakistan · 13 July – 22 August 2026
AI & Machine Learning / Research · Intern 231 · Group Lead, AI-05

[Final project](05-solar-pakistan/) · [My testing work](05-solar-pakistan/delivery/) · [Submission report](06-submission/Abdul-Wasay-Inquisitors-Submission.pdf) · [Certificates](01-learning/certificates/)

I started with Python, data analysis and prompt design, then explored how a chatbot can use a small collection of documents to answer questions. For our final project, I led a five-person team building **Solar Pakistan**, a web assistant for questions about solar energy in Pakistan. My responsibilities were integration testing, technical documentation and deployment.

[![Solar Pakistan project artwork showing a home with rooftop solar panels](05-solar-pakistan/frontend/src/assets/hero-solar-home.jpg)](05-solar-pakistan/)

## Solar Pakistan · Team AI-05

A visitor can ask how a hybrid system works, check which documents support the answer, or enter household usage to request a system estimate. The application handles these tasks in two different ways. The chatbot retrieves passages from a Pakistan-focused knowledge base and sends them to Gemini. A separate Python module calculates the estimates.

**What I worked on**

| Question I tested | Evidence |
| --- | --- |
| Does the API respond, and can it handle both a chat question and a recommendation request? | [Python smoke test](05-solar-pakistan/delivery/smoke_test.py) |
| How should the chatbot handle product comparisons, missing context and unrelated requests? | [32 test cases](05-solar-pakistan/delivery/TEST_CASES.md) |
| What did we verify during the internship? | [Original test report](05-solar-pakistan/delivery/TEST_REPORT.md) |
| How do the frontend, API and document retrieval fit together? | [Architecture and setup](05-solar-pakistan/) · [Deployment](05-solar-pakistan/delivery/DEPLOYMENT.md) |

## Learning and project work

| Stage | Work | Explore |
| --- | --- | --- |
| 01 | Git, Python, data analysis, AI fluency and retrieval-augmented generation | [Coursework and certificates](01-learning/) |
| 02 | Visual concepts, a TRAUMA logo reveal and a Lovable walkthrough | [Creative studio](02-creative-studio/) |
| 03 | A game website with a FastAPI assistant that answers questions about its world | [Hollowfall](03-hollowfall/) |
| 04 | A conversational prototype with session memory and local document search | [MAA Companion](04-maa/) |
| 05 | A team-built solar assistant with source references and a sizing calculator | [Solar Pakistan](05-solar-pakistan/) |
| 06 | Internship documents and the final portfolio in PDF and Word formats | [Submission](06-submission/) |

## From a fixed answer to a sourced response

In [Hollowfall](03-hollowfall/backend/main.py), the assistant first checks whether a question matches a known intent. [MAA](04-maa/backend/app.py) adds a conversation history for each session. In [Solar Pakistan](05-solar-pakistan/backend/app/rag.py), the retrieval step selects passages relevant to the question and the API returns source filenames with its answer.

That progression shaped the test plan. A useful test checks whether the answer matches its source and whether the assistant recognizes when the documents lack enough information.

Earlier implementations and team handoffs are in the [development archive](archive/). Each numbered project has its own setup instructions.
