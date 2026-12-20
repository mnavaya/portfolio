/* Pre-written answers about Morgan Navaya. Facts come from the portfolio only. */
window.MORGAN_KB = {
  greeting: "Hi. These answers were written in advance by Morgan. Ask about experience, education, projects, skills, work authorization, or how to get in touch.",
  starters: [
    "Who is Morgan Navaya?",
    "Is Morgan authorized to work in the U.S.?",
    "Which projects should I look at?",
    "How can I contact Morgan?"
  ],
  fallback: "<p>I don't have a prepared answer for that. These replies were written in advance by Morgan, and they cover background, experience, projects, skills, and work authorization.</p><p>For salary, or anything else not covered here, email <a href=\"mailto:morgan.navaya@slu.edu\">morgan.navaya@slu.edu</a>, message <a href=\"https://www.linkedin.com/in/morgan-navaya\" target=\"_blank\" rel=\"noopener\">LinkedIn</a>, or use the <a href=\"#contact\">contact section</a>.</p>",
  entries: [
    {
      id: "who",
      phrases: ["Who is Morgan Navaya?", "who is morgan", "who are you", "what do you do", "introduce yourself", "about morgan"],
      terms: [],
      answer: "<p>I am Morgan Navaya, a data analyst and a master's student in Analytics at Saint Louis University (GPA 4.0, expected May 2027). I have more than eight years of experience in monitoring and evaluation, ERP systems, and data-driven program management.</p><p>I am based in St. Louis, Missouri. I build dashboards, predictive models, and AI-assisted tools, especially where the work touches healthcare, supply-chain risk, or nonprofit impact.</p>",
      next: ["What experience does Morgan have?", "Which projects should I look at?", "How can I contact Morgan?"]
    },
    {
      id: "background",
      phrases: ["your background", "about yourself", "tell me about yourself", "career path", "my story", "where did you start"],
      terms: [],
      answer: "<p>I started in accounting, with a B.Acc. (Honors) from the University of Zimbabwe in June 2015. From there I spent more than eight years turning data into decisions in nonprofit, finance, and operations settings.</p><p>That included analytics and reporting at Alliance Development Africa Trust and ERP configuration in Sage Pastel and QuickBooks. I am now completing an M.S. in Analytics at Saint Louis University.</p>",
      next: ["What experience does Morgan have?", "Where did Morgan study?", "What is Morgan open to?"]
    },
    {
      id: "location",
      phrases: ["where are you based", "where is morgan based", "where do you live", "based in", "located", "missouri", "st louis", "saint louis missouri"],
      terms: ["based"],
      answer: "<p>I am based in St. Louis, Missouri. I am completing an M.S. in Analytics at Saint Louis University there, expected May 2027.</p>",
      next: ["Where did Morgan study?", "How can I contact Morgan?"]
    },
    {
      id: "experience",
      phrases: ["What experience does Morgan have?", "your experience", "work experience", "8 years", "eight years", "years of experience", "8+ years", "career experience"],
      terms: ["experience"],
      answer: "<p>I have 8+ years in monitoring and evaluation, ERP systems, and data-driven program management, across nonprofit, finance, and operations settings.</p><p>At Alliance Development Africa Trust I managed analytics and reporting for a revolving loan fund exceeding $150,000 that supported 10,000+ youth beneficiaries. Earlier I configured Sage Pastel and QuickBooks for multiple organizations and improved reporting efficiency by 80%+.</p>",
      next: ["Tell me about Alliance Development Africa Trust", "What ERP systems has Morgan used?", "Which projects should I look at?"]
    },
    {
      id: "alliance",
      phrases: ["Alliance Development Africa Trust", "alliance development", "africa trust", "revolving loan", "loan fund", "10000", "10 000", "60%"],
      terms: ["alliance"],
      answer: "<p>At Alliance Development Africa Trust I managed analytics and reporting for a revolving loan fund exceeding $150,000. The fund supported 10,000+ youth beneficiaries.</p><p>I built dashboards tracking KPIs, gender and age trends, and impact metrics. Those metrics showed that 60%+ of trained beneficiaries were operating sustainable businesses.</p>",
      next: ["Tell me about the youth dashboards", "What experience does Morgan have?"]
    },
    {
      id: "erp",
      phrases: ["ERP", "QuickBooks", "Sage Pastel", "pastel", "reporting efficiency", "80%+"],
      terms: ["erp", "quickbooks", "sage"],
      answer: "<p>Earlier in my career I configured ERP systems, Sage Pastel and QuickBooks, for multiple organizations. That work improved reporting efficiency by 80%+.</p>",
      next: ["What experience does Morgan have?", "Which tools does Morgan use?"]
    },
    {
      id: "education",
      phrases: ["Where did Morgan study?", "education", "saint louis university", "st louis university", "gpa", "4.0", "ms analytics", "m s analytics", "masters", "master's degree", "may 2027", "graduate school", "what degree"],
      terms: ["gpa", "slu"],
      answer: "<p>I am completing an M.S. in Analytics at Saint Louis University in St. Louis, Missouri, expected May 2027, with a GPA of 4.0.</p><p>I also hold a B.Acc. (Honors) from the University of Zimbabwe, awarded in June 2015.</p>",
      next: ["What is Morgan's undergraduate degree?", "What certifications does Morgan have?"]
    },
    {
      id: "undergrad",
      phrases: ["undergraduate", "university of zimbabwe", "zimbabwe", "b acc", "bacc", "bachelor", "honors", "honours", "accounting degree"],
      terms: ["zimbabwe", "accounting"],
      answer: "<p>My first degree is a B.Acc. (Honors) from the University of Zimbabwe, June 2015.</p>",
      next: ["Where did Morgan study?", "What experience does Morgan have?"]
    },
    {
      id: "certifications",
      phrases: ["What certifications does Morgan have?", "certifications", "certification", "safeguarding", "fundraising", "project management essentials", "social impact analysis"],
      terms: ["certified"],
      answer: "<p>My certifications are Project Management Essentials, Safeguarding in Aid, Nonprofit Fundraising, and Social Impact Analysis.</p>",
      next: ["What languages does Morgan speak?", "Where did Morgan study?"]
    },
    {
      id: "languages",
      phrases: ["languages", "what languages", "shona", "do you speak"],
      terms: ["shona", "english"],
      answer: "<p>I speak English at an advanced level, and Shona is my native language.</p>",
      next: ["What certifications does Morgan have?", "Where is Morgan based?"]
    },
    {
      id: "skills",
      phrases: ["Which tools does Morgan use?", "what tools", "which tools", "tools do you", "skills", "skill set", "tech stack"],
      terms: ["tools", "skills"],
      answer: "<p>My core tools are Python, SQL, Power BI, Excel, and local LLMs. I use pandas, scikit-learn, and Altair for analysis, and Power BI, DAX, and Excel for dashboards.</p><p>On the applied AI work I use PyTorch, transfer learning, PyTorch and Keras sequence models, and Hugging Face Transformers. I also work in KPI design, monitoring and evaluation, storytelling, and ERP systems (Sage Pastel and QuickBooks).</p>",
      next: ["What Python libraries does Morgan use?", "Does Morgan use Power BI?", "Which projects should I look at?"]
    },
    {
      id: "python",
      phrases: ["What Python libraries does Morgan use?", "pandas", "scikit", "sklearn", "scikit learn", "python", "bootstrap inference"],
      terms: ["pandas", "sklearn", "matplotlib"],
      answer: "<p>In Python I use pandas and scikit-learn for cleaning, exploration, and predictive modeling, plus Altair or Matplotlib for charts. Methods I have used include random forests, linear regression, K-means, Holt-Winters forecasting, and bootstrap inference.</p><p>K-means shows up twice: TechStream (At-Risk, Loyalists, High-Value Enterprises, and Growing Small) and TechGadget Online (Browsers, Researchers, and Power Buyers). Holt-Winters is the forecast in the supply-chain risk project.</p>",
      next: ["Tell me about TechStream", "Tell me about the supply chain project"]
    },
    {
      id: "dataviz",
      phrases: ["Power BI", "powerbi", "DAX", "excel", "dashboard", "sql", "database", "heatmap", "visualization", "data visualization"],
      terms: ["sql", "excel", "dax"],
      answer: "<p>For visualization I use Power BI, DAX, Excel, and Altair, with KPI cards, heatmaps, and dashboards aimed at a decision. The emergency-department dashboard is the Power BI example: 382 Synthea encounters, with Friday at 3 p.m. as the peak.</p><p>For data access I use SQL (joins, aggregation, and extraction) and REST APIs.</p>",
      next: ["Tell me about the emergency department dashboard", "Which tools does Morgan use?"]
    },
    {
      id: "projects",
      phrases: ["Which projects should I look at?", "your projects", "show me the projects", "what projects", "which projects", "list of projects", "case studies"],
      terms: [],
      answer: "<p>The analytics projects are an emergency-department staffing dashboard (382 Synthea encounters), TechStream customer analytics (1,000 SaaS records), a local supply-chain risk system, ESG benchmarking of five Chinese companies, a holiday revenue model for TechGadget Online, a clinic EMR app, a claims-denial agent, and youth economic-empowerment dashboards.</p><p>Applied deep learning, in <a href=\"https://github.com/mnavaya/portfolio\" target=\"_blank\" rel=\"noopener\">github.com/mnavaya/portfolio</a>, covers pneumonia detection, bike-share and Chicago ride-hail forecasting, Bill Briefs, a multi-agent assistant, RAG from scratch, and a clinic no-show risk project on synthetic Harare clinic data.</p>",
      next: ["Tell me about the deep learning projects", "Tell me about TechStream", "Tell me about the emergency department dashboard"]
    },
    {
      id: "ed",
      phrases: ["emergency department", "emergency room", "ed visit", "synthea", "staffing", "3 pm", "3pm", "friday afternoon"],
      terms: ["synthea"],
      answer: "<p>The Emergency Department Visit Patterns dashboard analyzes 382 Synthea ED encounters from 2019 to 2021 by hour, day, season, and age group. Peak demand is Friday at 3 p.m. Friday afternoons hold the highest sustained volume of the week, and adults 65+ drive that afternoon surge. Average daily visits were 1.19.</p><p>I built it in Power BI with DAX, for hospital staffing and resource planning. See <a href=\"#ed-visits\">the project card</a>.</p>",
      next: ["Does Morgan use Power BI?", "Tell me about the EMR project"]
    },
    {
      id: "techstream",
      phrases: ["TechStream", "tech stream", "churn", "customer analytics", "random forest", "0.898", "1521", "saas", "monthly contracts"],
      terms: ["churn", "techstream"],
      answer: "<p>TechStream Customer Analytics looks at a B2B SaaS dataset of 1,000 customers. Monthly contracts churned 6× more than multi-year contracts. A random forest aimed at recall of churners reached about 32% recall, with cross-validation and feature importance.</p><p>A linear regression for revenue had R² = 0.898 and an RMSE of $1,521. K-means found four segments: At-Risk, Loyalists, High-Value Enterprises, and Growing Small.</p><p>Code: <a href=\"https://github.com/mnavaya/customer-churn-revenue-analysis\" target=\"_blank\" rel=\"noopener\">customer-churn-revenue-analysis</a>. Notebook: <a href=\"https://nbviewer.org/github/mnavaya/customer-churn-revenue-analysis/blob/main/TechStream_Churn_Revenue_Analysis.ipynb\" target=\"_blank\" rel=\"noopener\">nbviewer</a>.</p>",
      next: ["Tell me about the holiday revenue model", "Which projects should I look at?"]
    },
    {
      id: "supply",
      phrases: ["supply chain", "stockout", "holt winters", "holt", "streamlit", "ollama", "inventory", "abc analysis", "safety stock", "reorder"],
      terms: ["stockout", "streamlit", "ollama"],
      answer: "<p>Supply Chain Risk Intelligence is a fully local forecasting and stockout-risk pipeline for healthcare testing operations. It has a command-line interface, a Streamlit app, and an optional local-LLM Inventory Health and Risk Report.</p><p>I clean weekly inventory, consumption, lead times, and vendor fill rates, forecast demand with Holt-Winters, calculate safety stock and reorder points, ABC-classify SKUs, and score stockout risk. There is also a rule-based inventory copilot.</p><p>Code: <a href=\"https://github.com/mnavaya/supplychain-risk-intelligence\" target=\"_blank\" rel=\"noopener\">supplychain-risk-intelligence</a>.</p>",
      next: ["What is Morgan interested in?", "Tell me about the Chicago ride-hail forecast"]
    },
    {
      id: "esg",
      phrases: ["ESG reporting", "ESG benchmark", "GRI", "SASB", "Alibaba", "Tencent", "BYD", "ICBC", "China Mobile", "sustainability reporting"],
      terms: ["esg", "gri", "sasb"],
      answer: "<p>ESG Reporting Benchmarking was a team project on Alibaba Group, Tencent, China Mobile, ICBC, and BYD. We compared their environmental, social, and governance disclosures with the GRI and SASB frameworks.</p><p>The result was a benchmarking presentation on disclosure strengths, materiality gaps, peer practices, and practical recommendations for stronger sustainability reporting.</p>",
      next: ["Tell me about the ESG internship", "Which projects should I look at?"]
    },
    {
      id: "ecommerce",
      phrases: ["TechGadget", "e commerce", "ecommerce", "holiday revenue", "cart additions", "54.77", "power buyers", "browsers", "researchers", "600 customers"],
      terms: ["techgadget"],
      answer: "<p>For TechGadget Online I studied holiday revenue on 600 customers. Moving from simple to multivariable regression cut RMSE from $459 to $229, about 50% lower error. Cart additions were the highest-ROI lever at $54.77 per unit.</p><p>I recommended about 50–60% of the budget on the cart experience, 25–30% on session and content, and 10–15% on search. K-means with K=3 split shoppers into Browsers, Researchers, and Power Buyers.</p>",
      next: ["Tell me about TechStream", "What Python libraries does Morgan use?"]
    },
    {
      id: "emr",
      phrases: ["EMR", "Bluffhill", "medical centre", "medical center", "rest api", "capstone", "patient records"],
      terms: ["emr", "bluffhill"],
      answer: "<p>Bluffhill Medical Centre EMR is my M.S. Analytics capstone. It is a Python application that pulls patient data from a REST API, cleans and standardizes the records, and delivers clinical views through a menu.</p><p>It validates input and handles errors, and it writes timestamped summaries, CSV exports, and bar, pie, and histogram charts of condition frequencies and demographics. Tools: Python, pandas, and Matplotlib.</p>",
      next: ["Tell me about the emergency department dashboard", "Tell me about the claims denial project"]
    },
    {
      id: "claims",
      phrases: ["claims denial", "claim denial", "denial patterns", "healthcare claims", "denials"],
      terms: ["denial", "denials"],
      answer: "<p>Healthcare Claims Denial LLM Agent was a group project. We built a local LLM agent that parses claims data, flags denial patterns, checks consistency so a recommendation stays supported, and writes a structured summary an analyst can review.</p>",
      next: ["Tell me about the EMR project", "Tell me about the multi-agent project"]
    },
    {
      id: "youth",
      phrases: ["youth dashboards", "youth economic", "logalto", "donor reporting", "sustainable business", "monitoring and evaluation dashboards", "m and e"],
      terms: ["logalto", "youth"],
      answer: "<p>The Youth Economic Empowerment dashboards covered multi-year programs and more than 10,000 youth beneficiaries. I tracked a revolving loan fund exceeding $150,000 and reported that 60%+ of trained beneficiaries were operating sustainable businesses.</p><p>The work used LogAlto, KPI tracking, gender and age trends, validated records for monthly reporting, and donor compliance.</p>",
      next: ["Tell me about Alliance Development Africa Trust", "What is Morgan interested in?"]
    },
    {
      id: "clinicnoshow",
      phrases: ["clinic no-show", "no show", "no-show", "no shows", "appointment reminders", "sms reminder", "overbooking", "harare clinic", "Tell me about the clinic no-show project"],
      terms: ["noshow", "overbooking"],
      answer: "<p>The clinic no-show project predicts which appointments at a synthetic four-clinician outpatient clinic in Harare will be missed, then uses the scores to pick who gets an extra SMS reminder and how much careful overbooking is safe. Logistic regression reached ROC-AUC 0.670 on the held-out October to December 2025 appointments.</p><p>The reminder rule sends about 60 messages a week, with 43.5% precision and 59.8% recall. One extra booking per clinician-day raised utilization from 57.1% to 60.3% with no overflow days, but that zero follows from how the synthetic data was built; overflow starts at three extra bookings.</p><p>Folder: <a href=\"https://github.com/mnavaya/portfolio/tree/main/clinic-noshow\" target=\"_blank\" rel=\"noopener\">clinic-noshow</a>.</p>",
      next: ["Tell me about the emergency department dashboard", "Which projects should I look at?"]
    },
    {
      id: "deeplearning",
      phrases: ["deep learning", "applied deep learning", "neural net", "neural network", "Tell me about the deep learning projects"],
      terms: [],
      answer: "<p>Applied deep learning is seven projects in <a href=\"https://github.com/mnavaya/portfolio\" target=\"_blank\" rel=\"noopener\">github.com/mnavaya/portfolio</a>: pneumonia detection with ResNet-18, bike-share demand with RNN, LSTM, and GRU, Chicago ride-hail forecasting, Bill Briefs with DistilBART, a multi-agent research assistant with Agno, RAG from scratch, and a clinic no-show risk project on synthetic Harare clinic data.</p><p>Each card on this page links to its folder. My GitHub profile is <a href=\"https://github.com/mnavaya\" target=\"_blank\" rel=\"noopener\">github.com/mnavaya</a>.</p>",
      next: ["Tell me about the pneumonia detection project", "What were the RAG results?", "Tell me about the Chicago ride-hail forecast"]
    },
    {
      id: "pneumonia",
      phrases: ["pneumonia", "pneumonia detection", "resnet", "resnet 18", "resnet18", "plain cnn", "false alarm", "false alarms", "86.22", "81.89"],
      terms: ["pneumonia", "resnet", "resnet18"],
      answer: "<p>In the pneumonia detection project I compared ResNet-18 with a plain CNN, using PyTorch and transfer learning. ResNet-18 reached 86.22% accuracy versus 81.89% for the plain CNN, with 32 fewer false alarms (112 to 80).</p><p>The trade-off is real: missed cases were 6 for ResNet-18 versus 1 for the plain CNN, so the ResNet missed more pneumonia. Training also took about 11× as long.</p><p>Folder: <a href=\"https://github.com/mnavaya/portfolio/tree/main/pneumonia-resnet-vs-cnn\" target=\"_blank\" rel=\"noopener\">pneumonia-resnet-vs-cnn</a>.</p>",
      next: ["Tell me about the deep learning projects", "What were the RAG results?"]
    },
    {
      id: "bikeshare",
      phrases: ["bike share", "bike-share", "bikeshare", "bicycle", "bike demand", "88.6", "82.2"],
      terms: ["bike", "bikeshare"],
      answer: "<p>The bike-share demand project forecasts demand with RNN, LSTM, and GRU sequence models in PyTorch and Keras. The GRU reached 88.6% versus 82.2% for a naive rule, which is 36% less error.</p><p>Folder: <a href=\"https://github.com/mnavaya/portfolio/tree/main/sequence-models-rnn-lstm-gru\" target=\"_blank\" rel=\"noopener\">sequence-models-rnn-lstm-gru</a>.</p>",
      next: ["How do the RNN LSTM and GRU models compare?", "Tell me about the Chicago ride-hail forecast"]
    },
    {
      id: "chicago",
      phrases: ["Chicago", "ride hail", "ridehail", "ride hailing", "253 million", "9636", "13652", "Tell me about the Chicago ride-hail forecast"],
      terms: ["chicago"],
      answer: "<p>The Chicago ride-hail forecast uses about 253 million trips from January 2024 to September 2026, plus weather and holidays. GRU reached 96.1%, LSTM 95.8%, SimpleRNN 94.6%, and a naive rule 94.5%.</p><p>That is 29% less error: MAE of 9,636 versus 13,652 trips per day.</p><p>Folder: <a href=\"https://github.com/mnavaya/portfolio/tree/main/chicago-ridehail-forecasting\" target=\"_blank\" rel=\"noopener\">chicago-ridehail-forecasting</a>.</p>",
      next: ["Tell me about the bike-share demand models", "How do the RNN LSTM and GRU models compare?"]
    },
    {
      id: "sequence",
      phrases: ["How do the RNN LSTM and GRU models compare?", "sequence model", "sequence models", "simple rnn", "simplernn"],
      terms: ["rnn", "lstm", "gru"],
      answer: "<p>Two forecasting projects use sequence models. On bike-share demand, the GRU reached 88.6% versus 82.2% for a naive rule, with 36% less error. Those models are PyTorch and Keras sequence models.</p><p>On Chicago ride-hail data, about 253 million trips from January 2024 to September 2026 plus weather and holidays, GRU reached 96.1%, LSTM 95.8%, SimpleRNN 94.6%, and a naive rule 94.5%. That is 29% less error (MAE 9,636 versus 13,652 trips per day).</p>",
      next: ["Tell me about the bike-share demand models", "Tell me about the Chicago ride-hail forecast"]
    },
    {
      id: "bills",
      phrases: ["Bill Briefs", "bill brief", "DistilBART", "distilbart", "ROUGE", "legislative", "summarizing bills", "rouge l", "20.5"],
      terms: ["distilbart", "rouge"],
      answer: "<p>Bill Briefs turns legislative bills into short briefs with DistilBART, using Hugging Face Transformers. Average ROUGE-L was 20.5 versus 10.0 for the baseline.</p><p>Folder: <a href=\"https://github.com/mnavaya/portfolio/tree/main/bill-briefs-distilbart\" target=\"_blank\" rel=\"noopener\">bill-briefs-distilbart</a>.</p>",
      next: ["What were the RAG results?", "Tell me about the deep learning projects"]
    },
    {
      id: "agents",
      phrases: ["multi-agent", "multi agent", "Agno", "citations", "tool calls", "research assistant"],
      terms: ["agno"],
      answer: "<p>The multi-agent research assistant uses Agno. On the reported run, 7 of 7 citations were verified and there were 0 failed tool calls.</p><p>Folder: <a href=\"https://github.com/mnavaya/portfolio/tree/main/multi-agent-agno\" target=\"_blank\" rel=\"noopener\">multi-agent-agno</a>.</p>",
      next: ["What were the RAG results?", "Tell me about the claims denial project"]
    },
    {
      id: "rag",
      phrases: ["RAG", "retrieval", "hit at 5", "hit 5", "mrr", "from scratch", "without rag", "What were the RAG results?"],
      terms: ["rag", "mrr"],
      answer: "<p>RAG from scratch is a retrieval-augmented generation project I built without handing retrieval to a framework. Hit@5 was 1.00 and MRR was 0.84. Fully correct answers were 73% with RAG versus 23% without it.</p><p>Folder: <a href=\"https://github.com/mnavaya/portfolio/tree/main/rag-from-scratch\" target=\"_blank\" rel=\"noopener\">rag-from-scratch</a>.</p>",
      next: ["Tell me about the multi-agent project", "Tell me about Bill Briefs"]
    },
    {
      id: "interests",
      phrases: ["interested in", "interests", "what interests", "healthcare analytics", "nonprofit impact", "supply chain risk", "real world impact", "real-world"],
      terms: ["interests"],
      answer: "<p>I am especially interested in healthcare analytics, supply-chain risk, and nonprofit impact measurement, and in work where data changes a real outcome.</p><p>That shows up in the emergency-department dashboard, the Bluffhill EMR app, the claims-denial agent, the supply-chain risk system, the youth loan-fund reporting, and the pneumonia-detection study.</p>",
      next: ["What is Morgan open to?", "Tell me about the supply chain project"]
    },
    {
      id: "workauth",
      phrases: [
        "Is Morgan authorized to work in the U.S.?",
        "authorized to work", "authorised to work", "work authorization", "work authorisation",
        "work permit", "can you work in the us", "can you work in the u s",
        "can you work in the united states", "can morgan work in the united states",
        "work in the united states", "eligible to work", "f-1", "f1", "stem opt",
        "visa", "visas", "sponsorship", "sponsor", "sponsors", "sponsored", "without sponsorship", "h1b"
      ],
      terms: ["opt", "visa", "f1", "sponsorship"],
      answer: "<p>I'm on an F-1 visa and eligible for OPT plus the STEM OPT extension, so up to 3 years of work authorization without sponsorship.</p><p>Recruiters can email <a href=\"mailto:morgan.navaya@slu.edu\">morgan.navaya@slu.edu</a> or message me on <a href=\"https://www.linkedin.com/in/morgan-navaya\" target=\"_blank\" rel=\"noopener\">LinkedIn</a> with questions.</p>",
      next: ["How can I contact Morgan?", "What is Morgan open to?"]
    },
    {
      id: "roles",
      phrases: ["What is Morgan open to?", "open to", "internships", "are you hiring", "what roles", "opportunities", "looking for work", "job search"],
      terms: ["hiring"],
      answer: "<p>I am open to analytics internships, healthcare or nonprofit data roles, and conversations about applying data to real-world impact.</p><p>The best way to start is email or LinkedIn, both listed in the <a href=\"#contact\">contact section</a>.</p>",
      next: ["How can I contact Morgan?", "Which projects should I look at?"]
    },
    {
      id: "contact",
      phrases: ["How can I contact Morgan?", "contact", "email", "linkedin", "get in touch", "reach you", "how do i reach", "slu.edu", "morgan.navaya"],
      terms: ["email", "linkedin"],
      answer: "<p>Email me at <a href=\"mailto:morgan.navaya@slu.edu\">morgan.navaya@slu.edu</a>. LinkedIn is <a href=\"https://www.linkedin.com/in/morgan-navaya\" target=\"_blank\" rel=\"noopener\">linkedin.com/in/morgan-navaya</a>.</p><p>GitHub profile: <a href=\"https://github.com/mnavaya\" target=\"_blank\" rel=\"noopener\">github.com/mnavaya</a>. Portfolio repo: <a href=\"https://github.com/mnavaya/portfolio\" target=\"_blank\" rel=\"noopener\">github.com/mnavaya/portfolio</a>. The same links are in the <a href=\"#contact\">contact section</a>.</p>",
      next: ["Where is Morgan's GitHub?", "What is Morgan open to?"]
    },
    {
      id: "github",
      phrases: ["Where is Morgan's GitHub?", "github", "github profile", "portfolio repo", "source code"],
      terms: ["github"],
      answer: "<p>My GitHub profile is <a href=\"https://github.com/mnavaya\" target=\"_blank\" rel=\"noopener\">github.com/mnavaya</a>. The portfolio repo, including the applied deep learning folders, is <a href=\"https://github.com/mnavaya/portfolio\" target=\"_blank\" rel=\"noopener\">github.com/mnavaya/portfolio</a>.</p><p>TechStream is at <a href=\"https://github.com/mnavaya/customer-churn-revenue-analysis\" target=\"_blank\" rel=\"noopener\">customer-churn-revenue-analysis</a>. Supply Chain Risk Intelligence is at <a href=\"https://github.com/mnavaya/supplychain-risk-intelligence\" target=\"_blank\" rel=\"noopener\">supplychain-risk-intelligence</a>.</p>",
      next: ["Which projects should I look at?", "How can I contact Morgan?"]
    },
    {
      id: "how",
      phrases: ["how do you work", "how i work", "your process", "your approach", "methodology", "four steps", "how morgan works"],
      terms: ["methodology"],
      answer: "<p>I work in four steps. I name the decision someone has to make. I clean and reconcile the records before I trust them. I use the simplest method that answers the question, from a dashboard to a neural net. Then I hand over the result with the limitation and the next step, including trade-offs.</p><p>The pneumonia study is an example: ResNet-18 was more accurate and raised fewer false alarms, and it also missed more cases and took about 11× as long to train.</p>",
      next: ["Tell me about the pneumonia detection project", "Which projects should I look at?"]
    },
    {
      id: "learning",
      phrases: ["Excelerate", "star performer", "internships have", "masterclass", "Jira", "Trello", "Freshdesk", "which internships", "ESG internship", "experiential", "remote internships"],
      terms: ["excelerate", "jira", "trello", "freshdesk"],
      answer: "<p>Through Excelerate I completed remote internships and masterclasses, with Star Performer recognition more than once.</p><p>Star Performer: Smart Automation and Workflow AI (Feb–Mar 2026), Customer Support Insights and Reporting, using Freshdesk data (Jan–Feb 2026), and Project Management Associate (Sep–Oct 2025).</p><p>Also completed: ESG Benchmarking Internship (Jan–Feb 2026), Data Visualization Trainee (Feb–Mar 2026), Data Visualization Associate (Nov–Dec 2025), Global Learning Innovation Associate (Nov–Dec 2025), and an Agile Project Planning Masterclass using Jira and Trello (Nov–Dec 2025).</p>",
      next: ["Tell me about the ESG project", "What certifications does Morgan have?"]
    },
    {
      id: "assistant",
      phrases: ["chatbot", "pre written", "prewritten", "who wrote", "are you a bot", "are you an ai", "are you ai", "this assistant", "api key", "are these answers"],
      terms: ["chatbot"],
      answer: "<p>These replies were written in advance by Morgan. The page matches your question to the closest prepared note. It does not call an outside model, and it does not use an API key.</p>",
      next: ["Who is Morgan Navaya?", "How can I contact Morgan?"]
    },
    {
      id: "resume",
      phrases: ["resume", "résumé", "cv", "curriculum vitae"],
      terms: ["cv", "resume"],
      answer: "<p>This page does not host a résumé file. Email <a href=\"mailto:morgan.navaya@slu.edu\">morgan.navaya@slu.edu</a> or message me on <a href=\"https://www.linkedin.com/in/morgan-navaya\" target=\"_blank\" rel=\"noopener\">LinkedIn</a> and ask for it.</p>",
      next: ["How can I contact Morgan?"]
    }
  ]
};
