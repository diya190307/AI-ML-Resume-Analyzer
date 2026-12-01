
import pandas as pd
import re

from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# Load job dataset
DATASET_PATH = Path(__file__).resolve().parent / "jobs.csv"

jobs = pd.read_csv(DATASET_PATH).fillna("")


# Skills available in the dataset
SKILLS = [
    "Python", "Java", "C", "C++", "JavaScript",
    "HTML", "CSS", "Django", "Flask",
    "SQL", "MySQL", "MongoDB", "PostgreSQL",
    "Spring Boot", "REST API", "OOP",
    "Machine Learning", "Deep Learning",
    "Scikit-learn", "Pandas", "NumPy",
    "Excel", "Data Analysis", "Data Structures",
    "GIT", "GITHUB", "React", "Bootstrap",
    "Artificial Intelligence", "NLP",
    "Statistics", "Database Management",
    "Kotlin", "Android", "XML",
    "Linux", "Networking", "Cyber Security",
    "AWS", "Docker"
]


def contains_skill(text, skill):
    pattern = r'(?<!\w)' + re.escape(skill.lower()) + r'(?!\w)'
    return bool(re.search(pattern, str(text).lower()))


def extract_skills(text):
    found = []

    for skill in SKILLS:
        if contains_skill(text, skill):
            found.append(skill)

    return found


def recommend_jobs(resume_text):

    if jobs.empty:
        return []

    job_texts = (
        jobs['title'].astype(str) + " " +
        jobs['required_skills'].astype(str) + " " +
        jobs['description'].astype(str)
    ).tolist()

    documents = [resume_text] + job_texts

    try:
        vectorizer = TfidfVectorizer(
            stop_words='english',
            ngram_range=(1, 2)
        )

        matrix = vectorizer.fit_transform(documents)

        similarities = cosine_similarity(
            matrix[0:1],
            matrix[1:]
        )[0]

    except ValueError:
        similarities = [0] * len(job_texts)

    results = []

    for index, score in enumerate(similarities):

        job = jobs.iloc[index]

        required = [
            skill.strip()
            for skill in str(job['required_skills']).split(',')
            if skill.strip()
        ]

        matched = [
            skill for skill in required
            if contains_skill(resume_text, skill)
        ]

        missing = [
            skill for skill in required
            if skill not in matched
        ]

        skill_score = (
            len(matched) / len(required) * 100
            if required else 0
        )

        similarity_score = float(score) * 100

        ats_score = (
            skill_score * 0.6 +
            similarity_score * 0.4
        )

        results.append({
            'title': str(job['title']),
            'description': str(job['description']),
            'skills': required,
            'matched_skills': matched,
            'missing_skills': missing,
            'match': round(similarity_score, 2),
            'match_score': round(similarity_score, 2),
            'ats_score': round(ats_score, 2)
        })

    results.sort(
        key=lambda item: item['match_score'],
        reverse=True
    )

    return results[:5]


def analyze_resume(resume_text):

    skills = extract_skills(resume_text)

    recommendations = recommend_jobs(resume_text)

    ats_score = (
        recommendations[0]['ats_score']
        if recommendations else 0
    )

    # Missing skills from the best matching job
    missing_skills = (
        recommendations[0]['missing_skills']
        if recommendations else []
    )

    # Skill category analysis
    categories = {
        'Programming': [
            'Python', 'Java', 'C', 'C++', 'JavaScript'
        ],
        'Web Development': [
            'HTML', 'CSS', 'Django', 'Flask',
            'React', 'Bootstrap', 'Spring Boot'
        ],
        'Database': [
            'SQL', 'MySQL', 'MongoDB', 'PostgreSQL'
        ],
        'AI / ML': [
            'Machine Learning', 'Deep Learning',
            'Scikit-learn', 'Pandas', 'NumPy',
            'Artificial Intelligence', 'NLP'
        ],
        'Other Skills': [
            'GIT', 'GITHUB', 'REST API', 'OOP',
            'Excel', 'Data Analysis', 'Linux'
        ]
    }

    category_scores = {}

    for category, category_skills in categories.items():

        matched_count = sum(
            1 for skill in category_skills
            if skill in skills
        )

        category_scores[category] = round(
            matched_count / len(category_skills) * 100,
            2
        )
        # Skill Distribution
    skill_distribution = {}

    for category, category_skills in categories.items():

        matched_skills = [
            skill for skill in category_skills
            if skill in skills
        ]

        skill_distribution[category] = len(matched_skills)
    # Improvement suggestions
    improvement_suggestions = []

    if missing_skills:
        improvement_suggestions.append(
            "Learn these missing skills: " +
            ", ".join(missing_skills)
        )

    if 'GIT' not in skills and 'GITHUB' not in skills:
        improvement_suggestions.append(
            "Learn Git and GitHub for version control."
        )

    if 'REST API' not in skills:
        improvement_suggestions.append(
            "Improve your knowledge of REST API development."
        )

    if not improvement_suggestions:
        improvement_suggestions.append(
            "Keep improving your technical skills and practical projects."
        )

    return {
        'skills': skills,
        'ats_score': round(ats_score, 2),
        'recommended_jobs': recommendations,
        'missing_skills': missing_skills,
        'category_scores': category_scores,
        'improvement_suggestions': improvement_suggestions,
        'skill_distribution': skill_distribution,
    }
