DOMAINS = [
    {
        "id": "Python Developer",
        "name": "Python Developer",
        "tagline": "Backend APIs, scripting, automation, and object-oriented Python engineering",
        "core_skills": [
            "python", "django", "flask", "fastapi", "oop", "object oriented",
            "sql", "sqlite", "postgresql", "mysql", "rest api", "restful",
            "git", "pandas", "pytest", "unittest", "data structures", "algorithms"
        ],
        "secondary_skills": [
            "docker", "linux", "json", "sqlalchemy", "async", "asyncio",
            "celery", "redis", "mongodb", "html", "css", "javascript", "aws",
            "virtual environment", "pip", "beautifulsoup", "selenium"
        ],
    },
    {
        "id": "Java Developer",
        "name": "Java Developer",
        "tagline": "Enterprise Java, Spring Boot, JDBC, OOP design, and backend services",
        "core_skills": [
            "java", "spring", "spring boot", "hibernate", "jpa", "jdbc",
            "oop", "object oriented", "collections", "multithreading",
            "sql", "mysql", "postgresql", "rest api", "maven", "gradle",
            "data structures", "algorithms", "git"
        ],
        "secondary_skills": [
            "junit", "microservices", "docker", "servlets", "jsp", "tomcat",
            "json", "oracle", "design patterns", "streams", "lambda", "linux", "aws"
        ],
    },
    {
        "id": "Full Stack Developer",
        "name": "Full Stack Developer",
        "tagline": "End-to-end web apps across frontend UI, backend APIs, and databases",
        "core_skills": [
            "html", "css", "javascript", "react", "node", "nodejs", "express",
            "python", "django", "fastapi", "java", "spring boot", "sql",
            "mongodb", "postgresql", "mysql", "rest api", "git", "typescript"
        ],
        "secondary_skills": [
            "tailwind", "bootstrap", "redux", "next.js", "nextjs", "docker",
            "jwt", "authentication", "oauth", "aws", "vite", "graphql", "testing"
        ],
    },
    {
        "id": "Web Developer",
        "name": "Web Developer",
        "tagline": "Responsive UI, modern HTML/CSS/JS, accessibility, and frontend frameworks",
        "core_skills": [
            "html", "html5", "css", "css3", "javascript", "react", "responsive",
            "bootstrap", "tailwind", "dom", "api", "fetch", "git", "ui", "ux",
            "typescript", "flex", "grid"
        ],
        "secondary_skills": [
            "sass", "scss", "vue", "angular", "next.js", "vite", "webpack",
            "figma", "seo", "accessibility", "json", "node", "firebase", "wordpress"
        ],
    },
    {
        "id": "Data Science",
        "name": "Data Science",
        "tagline": "Statistical analysis, data wrangling, visualization, and predictive modeling",
        "core_skills": [
            "python", "pandas", "numpy", "sql", "statistics", "probability",
            "matplotlib", "seaborn", "scikit-learn", "sklearn", "data analysis",
            "data visualization", "machine learning", "excel", "jupyter", "eda"
        ],
        "secondary_skills": [
            "r", "power bi", "tableau", "regression", "classification",
            "clustering", "feature engineering", "hypothesis testing", "mysql",
            "postgresql", "scipy", "plotly", "big data", "git"
        ],
    },
    {
        "id": "Artificial Intelligence & Machine Learning",
        "name": "Artificial Intelligence & Machine Learning",
        "tagline": "ML algorithms, deep learning, NLP, neural networks, and model evaluation",
        "core_skills": [
            "python", "machine learning", "deep learning", "neural network",
            "tensorflow", "pytorch", "keras", "scikit-learn", "sklearn",
            "nlp", "natural language processing", "computer vision", "opencv",
            "numpy", "pandas", "linear algebra", "classification", "regression"
        ],
        "secondary_skills": [
            "transformer", "llm", "huggingface", "cnn", "rnn", "lstm",
            "reinforcement learning", "model deployment", "fastapi", "flask",
            "matplotlib", "seaborn", "sql", "git", "cuda", "rag"
        ],
    },
    {
        "id": "Software Testing",
        "name": "Software Testing",
        "tagline": "Manual & automated QA, test planning, bug tracking, and API testing",
        "core_skills": [
            "software testing", "manual testing", "automation testing", "selenium",
            "test cases", "test plan", "bug tracking", "jira", "sdlc", "stlc",
            "regression testing", "unit testing", "api testing", "postman",
            "sql", "java", "python", "pytest", "junit"
        ],
        "secondary_skills": [
            "testng", "cucumber", "cypress", "playwright", "jmeter",
            "performance testing", "smoke testing", "sanity testing",
            "black box", "white box", "agile", "scrum", "git", "ci/cd"
        ],
    },
]

DOMAIN_MAP = {d["id"]: d for d in DOMAINS}
