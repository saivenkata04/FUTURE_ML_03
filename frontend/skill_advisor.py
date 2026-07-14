"""Resume skill extraction and trending skill recommendation helpers."""

from __future__ import annotations

import re
from dataclasses import dataclass

import pandas as pd
from werkzeug.datastructures import FileStorage

from src.skill_extractor import extract_skills


@dataclass(frozen=True)
class TrendingSkill:
    """A current skill recommendation with matching aliases."""

    skill: str
    category: str
    reason: str
    aliases: tuple[str, ...]


TRENDING_SKILLS: tuple[TrendingSkill, ...] = (
    TrendingSkill("Generative AI", "AI", "AI tools are becoming useful across technical and non-technical roles.", ("generative ai", "genai", "llm", "large language model", "chatgpt", "copilot")),
    TrendingSkill("Machine Learning", "AI", "ML remains important for prediction, automation, personalization, and analytics work.", ("machine learning", "ml", "classification", "regression", "supervised learning")),
    TrendingSkill("AI Agents", "AI", "Agentic AI is growing for automating multi-step business and developer workflows.", ("ai agent", "agentic ai", "autonomous agent", "multi-agent", "tool calling")),
    TrendingSkill("Prompt Engineering", "AI", "Prompting helps candidates work effectively with LLMs and AI copilots.", ("prompt engineering", "prompt design", "prompting", "few-shot")),
    TrendingSkill("Big Data", "Data", "Big data is repeatedly cited as a fast-growing future-work skill.", ("big data", "spark", "hadoop", "distributed data", "data lake")),
    TrendingSkill("Data Analytics", "Data", "Analytics turns business data into decisions and is valuable in many roles.", ("data analytics", "data analysis", "analytics", "business analytics")),
    TrendingSkill("SQL", "Data", "SQL is a practical foundation for structured data work.", ("sql", "mysql", "postgresql", "sqlite", "oracle")),
    TrendingSkill("Python", "Programming", "Python is widely used for automation, analytics, AI, and backend work.", ("python",)),
    TrendingSkill("Cloud Computing", "Cloud", "Cloud platforms support modern deployment, data, AI, and enterprise systems.", ("cloud", "aws", "azure", "gcp", "google cloud")),
    TrendingSkill("Cybersecurity", "Security", "Cybersecurity and AI-security hybrid skills are in strong demand.", ("cybersecurity", "cyber security", "security", "network security", "siem")),
    TrendingSkill("MLOps", "AI Engineering", "MLOps helps deploy, monitor, and maintain production ML systems.", ("mlops", "model deployment", "model monitoring", "ml pipeline")),
    TrendingSkill("Docker and Kubernetes", "DevOps", "Containers and orchestration are useful for scalable deployment.", ("docker", "kubernetes", "container", "containerization")),
    TrendingSkill("APIs", "Backend", "API skills connect apps, AI services, data platforms, and business systems.", ("api", "rest api", "restful", "graphql", "fastapi", "flask")),
    TrendingSkill("Data Visualization", "Data", "Visualization helps communicate insights clearly.", ("data visualization", "tableau", "power bi", "matplotlib", "seaborn", "plotly")),
    TrendingSkill("Responsible AI", "AI Governance", "AI governance, safety, ethics, and compliance are growing with AI adoption.", ("responsible ai", "ai ethics", "ai governance", "model risk", "compliance")),
    TrendingSkill("Communication", "Professional", "Communication is more valuable as AI handles routine tasks.", ("communication", "presentation", "stakeholder", "collaboration", "leadership")),
)


TEXT_COLUMNS = ("Resume_str", "resume_text", "Resume", "text", "summary", "profile", "content")


def normalize_text(text: str) -> str:
    """Normalize text for skill matching."""
    text = text.lower()
    text = re.sub(r"[^a-z0-9+#.\-\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def _contains_alias(text: str, alias: str) -> bool:
    pattern = r"\b" + re.escape(alias.lower()) + r"\b"
    return re.search(pattern, text) is not None


def _read_csv_text(uploaded_file: FileStorage) -> str:
    uploaded_file.stream.seek(0)
    frame = pd.read_csv(uploaded_file)
    matched_columns = [column for column in TEXT_COLUMNS if column in frame.columns]

    if matched_columns:
        return " ".join(
            frame[column].fillna("").astype(str).str.cat(sep=" ")
            for column in matched_columns
        )

    text_columns = frame.select_dtypes(include=["object"]).columns.tolist()
    return " ".join(
        frame[column].fillna("").astype(str).str.cat(sep=" ")
        for column in text_columns
    )


def _read_pdf_text(uploaded_file: FileStorage) -> str:
    try:
        from PyPDF2 import PdfReader
    except ImportError as exc:
        raise RuntimeError("PDF upload requires PyPDF2. Run pip install -r requirements.txt.") from exc

    uploaded_file.stream.seek(0)
    reader = PdfReader(uploaded_file.stream)
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def extract_text_from_upload(uploaded_file: FileStorage) -> str:
    """Extract text from a PDF, TXT, or CSV resume upload."""
    filename = (uploaded_file.filename or "").lower()

    if filename.endswith(".csv"):
        return _read_csv_text(uploaded_file)

    if filename.endswith(".pdf"):
        return _read_pdf_text(uploaded_file)

    uploaded_file.stream.seek(0)
    return uploaded_file.read().decode("utf-8", errors="ignore")


def analyze_resume_text(text: str) -> dict:
    """Extract resume skills and recommend missing trending skills."""
    normalized = normalize_text(text)
    detected_skills = {skill.title() for skill in extract_skills(text)}
    matched_trending = []

    for trending_skill in TRENDING_SKILLS:
        if any(_contains_alias(normalized, alias) for alias in trending_skill.aliases):
            matched_trending.append(trending_skill)
            detected_skills.add(trending_skill.skill)

    matched_names = {skill.skill for skill in matched_trending}
    recommendations = [skill for skill in TRENDING_SKILLS if skill.skill not in matched_names][:8]
    readiness_score = round((len(matched_trending) / len(TRENDING_SKILLS)) * 100, 2)

    return {
        "detected_skills": sorted(detected_skills),
        "matched_trending": matched_trending,
        "recommendations": recommendations,
        "readiness_score": readiness_score,
        "total_detected": len(detected_skills),
        "resume_words": len(normalized.split()),
    }
