
import os
import time
from google import genai


def analyze_resume_with_ai(resume_text):

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        return "Gemini API key not found. Please check your .env file."

    prompt = f"""
You are a professional resume reviewer and career advisor.

Carefully analyze the resume provided below.

IMPORTANT RULES:
- Give feedback based only on information present in the resume.
- Never invent skills, qualifications, experience, projects or achievements.
- Do not assume a skill is missing just because it is not mentioned.
- Separate confirmed weaknesses from skills that the candidate may consider learning.
- Give practical and beginner-friendly suggestions.
- Use clear, professional and encouraging language.
- Avoid repeating the same suggestion.
- Do not write a complete fictional project or experience for the candidate.
- If project details are missing, explain what details the candidate should add.
- Do not include unnecessary introductory or concluding text.

OUTPUT FORMAT:
Use clean Markdown with proper headings, bold text and bullet points.
Do not escape Markdown symbols with backslashes.
Do not use HTML tags or code fences.

Use exactly these sections:

## 1. Overall Resume Review
Give a short assessment of the resume and its suitability for the candidate's target role.

## 2. Strengths
List the strongest points actually supported by the resume.

## 3. Weaknesses
List specific issues found in the resume. Explain why each issue matters.

## 4. Skills to Consider Learning
Suggest relevant skills for the target role.
Clearly distinguish recommended skills from skills confirmed as missing.

## 5. Personalized Improvement Suggestions
Give specific, actionable steps to improve this resume.

## 6. Resume Improvement Examples
Provide improvements for the resume's summary, contact details or project descriptions only when relevant.
Clearly label sample wording as an example, not as existing experience.

Keep the review concise, readable and useful for a student or fresher.

RESUME:
{resume_text}
"""

    models = [
        "gemini-3.8-flash",
        "gemini-3.5-flash-lite"
    ]

    try:
        client = genai.Client(api_key=api_key)

        for model in models:
            for attempt in range(2):
                try:
                    response = client.models.generate_content(
                        model=model,
                        contents=prompt
                    )

                    if response.text:
                        return response.text.strip()

                    return "Gemini did not generate a response."

                except Exception as error:
                    error_text = str(error)

                    temporary_errors = [
                        "503",
                        "UNAVAILABLE",
                        "429",
                        "RESOURCE_EXHAUSTED",
                        "500",
                        "INTERNAL",
                        "504"
                    ]

                    if any(code in error_text for code in temporary_errors):
                        if attempt == 0:
                            time.sleep(2)
                            continue

                        break

                    return f"AI Analysis Error: {error}"

        return (
            "Gemini AI is temporarily busy. "
            "Please try uploading your resume again later."
        )

    except Exception as error:
        return f"AI Analysis Error: {error}"
