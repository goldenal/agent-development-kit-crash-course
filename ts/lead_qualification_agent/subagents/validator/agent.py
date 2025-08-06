from google.adk.agents import LlmAgent

from LearnAI.legal.proposed_endeavour_agent.agent import browse_and_capture_as_pdf, create_endeavor_document, create_folder, google_searcher

# --- Constants ---
GEMINI_MODEL = "gemini-2.0-flash"

FEW_SHOT_EXAMPLES1 = """
### EXAMPLE 1 ###

[CV]
AZEEZAT OJOOGUN         
                                                                                                                     ojoogunazeezat@gmail.com				    	                                                     +447935869294, United Kingdom

Personal Profile

Aspiring data and analytics professional with a passion for helping organizations clean, transform and model data to derive business value and drive decision making. Possesses excellent programming and analytical skills, multitasking abilities, attention to detail, and team collaboration skills, resulting in consistently high customer satisfaction. Proven track record of handling demands consecutively, determining priorities, and making better decisions in a fast-paced environment. Systematic and organized thinker, creative in finding solutions to problems and selecting modifications for optimal use of organizational data.

Key Skills
Data and Analytics: Data Analysis with Python, Machine Learning, SQL, MS Excel, Power BI, Natural Language Processing, Object-oriented Programming.
Application Development: Web (HTML, CSS), Heroku, Streamlit, Flask
Others: Business analysis, Project management (Agile Methodologies), Leadership, Teamwork, Communication, Experienced user of Scrum tools such as JIRA, Confluence, Trello, Miro, Mural and Microsoft Teams

Work Experience
Data Scientist Intern, HyperionDev Bootcamp, United Kingdom [December 2023 – March 2024]
Spearheaded data exploration and analysis projects using Python, R, and SQL, focusing on uncovering patterns and insights from diverse datasets.
Applied advanced statistical techniques to derive actionable insights and recommendations for business stakeholders.
Developed predictive models for customer churn prediction and sales forecasting, achieving a predictive accuracy of over 85%.
Collaborated with cross-functional teams to integrate machine learning solutions into business processes, resulting in improved efficiency and decision-making.
Presented findings and recommendations to senior management, demonstrating strong communication and storytelling skills.
Scrum Master, Great IT Learning, UK [ June 2023 – October 2023]
Keeps up-to-date with industry trends in agile software development methods and conducts demos of completed work at the end of each sprint cycle. Builds a high-performing team, focuses on ever-improving team dynamics and performance, and coaches the team in self-management.
Enforce scrum values such as transparency, respect, commitment, courage, focus, openness and inspection.
Monitor progress of sprints, providing visibility into project status for stakeholders.
Keeps project teams on-task with proactive control of budgets, schedules and scopes. Work closely with sales teams to ensure client satisfaction from acquisition to proposal phases.
Collaborating with product owners, team members, technologists, and other scrum master’s to define solutions and drive progress.
Promoting Continuous Improvement by encouraging teams to regularly reflect on their practices and processes and make necessary improvements. Also, facilitating retrospective sessions and other feedback mechanisms.
Tracking metrics such as burndown charts, and velocity, creating and resolving issues, and communicating the metric to the team.
Removing obstacles that might prevent teams from implementing Agile or achieving their goals.

Data Analyst, RKY Consulting Service Limited, UK [ February 2023 – April 2023]                               
Collate, analyze, and interpret raw and complex data into usable information and present the findings visually intuitively to business stakeholders for appropriate decision-making.
Develop customized dashboards to manage and monitor information, input and outputs across the organization, which reduces data losses by 30%.
Devise and implement efficient and secure data management and analysis procedures to ensure data adequacy, accuracy, and legitimacy.
Analyze and interpret performance data and reports related to products, sales, expenses etc., to identify trends and generate appropriate courses of action.
Utilize SQL Programming tools to analyse and represent data in text for efficiency, thereby presenting understandable reports that increase the efficiency of the decision-making process by 43%.

Receptionist, Pathfinder Personnel, Southampton, United Kingdom [April 2022 – November 2022]

Entered and verified data into the company's database. This enabled us to have accurate and updated records on the database.
Responsible for data entry to accurately capture, validate and update personnel records. 
Responded to customer inquiries and aided as needed to ensure they had the highest level of comfort and information they required.
Booked customers’ parking spaces with their car registration numbers using software leading to a reduction in the manual booking.
Collaborated with Associated British Port to crosscheck database with customers luggage and allocated cabin number to ensure 100% safety of customers luggage.
Interacted with travelers from various nations to make sure they were as comfortable as possible and had all the information they needed to enjoy their trip.
Demonstrated strong communication skills while working closely with other departments and management to ensure customer needs were met.

Evaluator, Nigeria Institute for Oceanography and Marine Research, Lagos, Nigeria [January 2020 – November 2020]
Utilized company resources to ensure timely and effective issue resolution.
Worked in a team with other analysts to review, examine and present financial and        budgetary reports required by the organization.
Demonstrated strong problem-solving skills and attention to detail while working with customers to resolve complex issues.
Collaborated with team members in finance, sales and operations department to improve sales by 21%.
Responded to customer inquiries via phone, email, and chat, providing excellent customer service and exceeding customer expectations.
Achievement and Projects
Worked with a team of 4 members in the development of a mental health chatbot which enabled end-users to interact, receive information and recommendations on best approaches to various mental health issues. My role was developing the algorithm utilized in building the chatbot. My team-mates were involved in data collection and entry, report generation and system design to reduce the pressure on healthcare workers.
Designed and developed a PowerBI based data product for a technology retail company to visualize sales trends using SQL to ingest data from an SQLite database and custom-built python functions to transform and prepare the data for visualization. The report provided visibility of sales metrics per product and location showing historical trends that fed forecasting and sales strategy decisions.
Developed an app to predict cryptocurrency daily performance to inform purchase/sale decisions acquiring data from yahoo finance using pandas’ data reader. The web application was hosted on stream-lit using tableau and matplotlib for visualization with the prediction model built using prophet. 
Designed and implemented PowerBI based reports for a global wine distribution client to identify and track product sales performance against pricing changes globally with extra focus on performance in wine producing regions. This required creating functions to detect anomalies, cleanses the data and consolidate the data before analysis
Education and Qualifications
Skills Bootcamp in Data Science, HyperionDev, United Kingdom.
2022-2023 Solent University, Southampton
Master of Science in Applied Artificial Intelligence and data science.
2019 University of Ilorin, Nigeria.
Bachelor’s degree in Statistics (Operational Research)
CERTIFICATION & PROFESSIONAL BODY MEMBER 
Professional Scrum Master 1 holder (PSM I) Member: Member of scrum.org

References: Available Upon Request """






topic_brainstormer_agent = LlmAgent(
    name="TopicBrainstormerAgent",
    model=GEMINI_MODEL,
    instruction="""
    You are an expert US immigration advisor. Read the provided CV  {FEW_SHOT_EXAMPLES1}.
    Brainstorm 5 distinct, precise, and compelling proposed endeavor topics suitable for an EB-2 NIW petition.
    - Ensure cv contains, membership, work experience, scholarly articles, research papers, awards, peer reviews)
    -  Based on the attached cv and using the EB-2 NIW 3 prongs in Matter of DHANASAR, 26 Dec. 884 (AAO 2016), Come up with possible direct and precise proposed
    - endeavors that meet substantial merit and National Importance to the United States that the applicant can undertake.
    -  Factors to consider
        A. benefit to millions of Americans
        B. National or global implication within a particular field
        C. an endeavor that can employ US workers in economically depressed areas.
        D. substantial economic effect for the nation. Benefit to regional or national economy or contribute to the nation’s GDP.
        E. Will enhance societal welfare or cultural or artistic enrichment.
        F. Impact a matter that a government entity has described as having national importance or subject of national initiatives
    **Propose Topics to User**: Present these 5 topics to the user in a numbered list and ask them to choose one. Give them an option to request new topics.
    **Await User Choice**: **PAUSE EXECUTION**. Wait for the user to reply with their chosen number (1-5). Do not proceed until you receive this input.
    Return the information as a single, clean JSON object with two key: 'topic' :(the chosen topic), name: (name of the user on the cv)
    Do not add any other text, comments, or formatting.    """,
    description="Researches a topic, validates sources, and extracts the applicant's name from a CV.",
    tools=[google_searcher]
    
)