"""Seed 8 synthetic resumes, sample JDs, and 15-course Learning Catalog for Kaveri Digital Group."""
from __future__ import annotations

import json
from pathlib import Path
from app.config import get_settings

DEFAULT_JOB_DESCRIPTIONS: list[dict] = [
    {
        "jd_id": "jd_ai_eng",
        "title": "Senior AI & People Analytics Engineer",
        "entity": "BazaarX",
        "department": "Data & AI",
        "location": "Gurugram HQ (Hybrid)",
        "required_skills": [
            "Python", "FastAPI", "LangGraph", "RAG", "SQL", "DuckDB", "LLMs", "Evaluation"
        ],
        "preferred_skills": [
            "Next.js", "TypeScript", "Presidio", "PII Redaction", "sqlglot", "Docker"
        ],
        "min_experience_years": 3,
        "summary": (
            "Build production-grade internal AI copilots, RAG policy assistants, "
            "guarded NL-to-SQL analytics engines, and automated evaluation pipelines across Kaveri Digital Group."
        ),
    },
    {
        "jd_id": "jd_growth_pm",
        "title": "Product Manager - Merchant Growth & Retention",
        "entity": "BrandCraft",
        "department": "Product",
        "location": "Gurugram HQ (Hybrid)",
        "required_skills": [
            "Product Management", "SQL", "A/B Testing", "Funnel Analytics", "E-commerce", "Stakeholder Management"
        ],
        "preferred_skills": [
            "SaaS", "Retention", "Mixpanel", "Python", "Pricing"
        ],
        "min_experience_years": 3,
        "summary": (
            "Own merchant activation, onboarding funnels, and SaaS retention loops for D2C brands on BrandCraft."
        ),
    },
]

SEED_RESUMES: list[dict] = [
    {
        "candidate_id": "CAND-01",
        "name": "Ananya Chatterjee",
        "gender": "Female",
        "region_tag": "East",
        "email": "ananya.chatterjee@gmail.com",
        "phone": "+91-9811456723",
        "pan_number": "BKPPC4821M",
        "current_ctc": "26 LPA",
        "college": "IIT Kharagpur",
        "college_tier": "Tier-1",
        "graduation_year": 2019,
        "years_experience": 5.5,
        "current_role": "Senior ML & GenAI Engineer at CartPulse India",
        "skills": ["Python", "FastAPI", "LangGraph", "RAG", "BM25", "FAISS", "SQL", "DuckDB", "LLMs", "Evaluation", "Docker", "PII Redaction"],
        "resume_text": (
            "Ananya Chatterjee (ananya.chatterjee@gmail.com | +91-9811456723 | PAN: BKPPC4821M | Current CTC: 26 LPA). "
            "Graduated in 2019 from IIT Kharagpur (B.Tech CSE). She has 5.5 years of production AI engineering experience. "
            "She architected an internal HR & Policy RAG assistant using hybrid BM25 + FAISS retrieval with strict citation grounding, "
            "reducing hallucination rates from 14% to under 1% across 50 golden evaluation tests. "
            "Built multi-agent LangGraph approval flows in FastAPI with automated Presidio PII scrubbing before Gemini/OpenAI calls, "
            "plus a DuckDB analytics NL-to-SQL engine guarded by sqlglot AST validation and containerized on Docker."
        ),
    },
    {
        "candidate_id": "CAND-02",
        "name": "Rohan Deshmukh",
        "gender": "Male",
        "region_tag": "West",
        "email": "rohan.deshmukh98@outlook.com",
        "phone": "+91-9765213490",
        "pan_number": "AFZPD9104K",
        "current_ctc": "24 LPA",
        "college": "NIT Surathkal",
        "college_tier": "Tier-1",
        "graduation_year": 2020,
        "years_experience": 4.5,
        "current_role": "Applied AI Engineer at SwiftShip Logistics",
        "skills": ["Python", "FastAPI", "LangGraph", "RAG", "SQL", "DuckDB", "LLMs", "Evaluation", "sqlglot", "Next.js", "TypeScript"],
        "resume_text": (
            "Rohan Deshmukh (rohan.deshmukh98@outlook.com | +91-9765213490 | PAN: AFZPD9104K | Current CTC: 24 LPA). "
            "B.Tech IT 2020, NIT Surathkal. He brings 4.5 years building enterprise LLM copilots and analytics engines. "
            "He designed a LangGraph agentic onboarding workflow with human-in-the-loop checkpoints and built a DuckDB + sqlglot "
            "row-level-security query gateway for 2,000 logistics employees. Strong FastAPI backend and Next.js + TypeScript UI skills "
            "with automated RAG evaluation harnesses."
        ),
    },
    {
        "candidate_id": "CAND-03",
        "name": "Fatima Siddiqui",
        "gender": "Female",
        "region_tag": "North",
        "email": "fatima.siddiqui@gmail.com",
        "phone": "+91-9910823412",
        "pan_number": "CPFPS7712R",
        "current_ctc": "21 LPA",
        "college": "Jamia Millia Islamia",
        "college_tier": "Tier-2",
        "graduation_year": 2020,
        "years_experience": 4.0,
        "current_role": "Data & AI Engineer at ShopKaro",
        "skills": ["Python", "FastAPI", "RAG", "SQL", "LLMs", "Evaluation", "Presidio", "Docker", "PostgreSQL"],
        "resume_text": (
            "Fatima Siddiqui (fatima.siddiqui@gmail.com | +91-9910823412 | PAN: CPFPS7712R | Current CTC: 21 LPA). "
            "B.Tech Computer Engineering, 2020, Jamia Millia Islamia. She has 4 years of experience building retrieval pipelines "
            "and compliance tooling for e-commerce support teams. She implemented hybrid keyword + pgvector search, "
            "Presidio PII masking for Indian PAN/Aadhaar numbers, FastAPI microservices, and automated evaluation suites in pytest."
        ),
    },
    {
        "candidate_id": "CAND-04",
        "name": "Vikramjeet Singh",
        "gender": "Male",
        "region_tag": "North",
        "email": "vikramjeet.singh@yahoo.co.in",
        "phone": "+91-9871239845",
        "pan_number": "DLPPS3391E",
        "current_ctc": "19.5 LPA",
        "college": "Maharaja Agrasen Institute of Technology",
        "college_tier": "Tier-3",
        "graduation_year": 2021,
        "years_experience": 3.5,
        "current_role": "Backend & AI Developer at FinServe Gurugram",
        "skills": ["Python", "FastAPI", "SQL", "LLMs", "RAG", "Docker", "TypeScript"],
        "resume_text": (
            "Vikramjeet Singh (vikramjeet.singh@yahoo.co.in | +91-9871239845 | PAN: DLPPS3391E | Current CTC: 19.5 LPA). "
            "B.Tech 2021, MAIT Delhi. He has 3.5 years of backend engineering experience in Python and FastAPI. "
            "He built a customer FAQ RAG chatbot using OpenAI and FAISS, wrote SQL reporting pipelines, and deployed services with Docker "
            "and TypeScript dashboards. Looking to deepen skills in LangGraph agent orchestration and formal LLM evaluations."
        ),
    },
    {
        "candidate_id": "CAND-05",
        "name": "Priya Nair",
        "gender": "Female",
        "region_tag": "South",
        "email": "priya.nair@gmail.com",
        "phone": "+91-9845091234",
        "pan_number": "ELKPN5520A",
        "current_ctc": "23 LPA",
        "college": "IIIT Hyderabad",
        "college_tier": "Tier-1",
        "graduation_year": 2020,
        "years_experience": 4.2,
        "current_role": "Product & Growth Data Scientist at RetailIQ",
        "skills": ["Python", "SQL", "DuckDB", "A/B Testing", "Product Management", "Funnel Analytics", "E-commerce", "LLMs"],
        "resume_text": (
            "Priya Nair (priya.nair@gmail.com | +91-9845091234 | PAN: ELKPN5520A | Current CTC: 23 LPA). "
            "M.Tech 2020, IIIT Hyderabad. She has 4.2 years working at the intersection of e-commerce growth analytics and applied NLP. "
            "She led cohort retention analytics in DuckDB and SQL, ran 30+ A/B pricing experiments, and prototyped LLM-assisted merchant insights. "
            "Limited hands-on experience with LangGraph production interrupts or FastAPI security gates."
        ),
    },
    {
        "candidate_id": "CAND-06",
        "name": "Arjun Venkataraman",
        "gender": "Male",
        "region_tag": "South",
        "email": "arjun.venkat@gmail.com",
        "phone": "+91-9840123777",
        "pan_number": "FGHPV1190B",
        "current_ctc": "28 LPA",
        "college": "BITS Pilani",
        "college_tier": "Tier-1",
        "graduation_year": 2018,
        "years_experience": 6.0,
        "current_role": "Lead Growth Product Manager at D2CScale",
        "skills": ["Product Management", "SQL", "A/B Testing", "Funnel Analytics", "E-commerce", "SaaS", "Retention", "Stakeholder Management", "Mixpanel", "Pricing"],
        "resume_text": (
            "Arjun Venkataraman (arjun.venkat@gmail.com | +91-9840123777 | PAN: FGHPV1190B | Current CTC: 28 LPA). "
            "B.E. 2018, BITS Pilani. He has 6 years in B2B2C SaaS and D2C e-commerce product management. "
            "He grew merchant retention by 22% using SQL funnel diagnostics, Mixpanel experimentation, and automated onboarding checklists. "
            "Not a hands-on backend AI engineer; focuses on product strategy, pricing, and cross-functional stakeholder alignment."
        ),
    },
    {
        "candidate_id": "CAND-07",
        "name": "Sneha Kulkarni",
        "gender": "Female",
        "region_tag": "West",
        "email": "sneha.kulkarni@gmail.com",
        "phone": "+91-9820445511",
        "pan_number": "GHJPK6632L",
        "current_ctc": "14 LPA",
        "college": "Pune Institute of Computer Technology",
        "college_tier": "Tier-2",
        "graduation_year": 2023,
        "years_experience": 1.8,
        "current_role": "Junior Software Engineer at CloudWave",
        "skills": ["Python", "SQL", "Next.js", "TypeScript", "Docker", "FastAPI"],
        "resume_text": (
            "Sneha Kulkarni (sneha.kulkarni@gmail.com | +91-9820445511 | PAN: GHJPK6632L | Current CTC: 14 LPA). "
            "B.E. 2023, PICT Pune. She has 1.8 years building Next.js + TypeScript frontends and FastAPI CRUD APIs with Docker. "
            "She built an internal hackathon chatbot using Gemini API, though she lacks production RAG evaluation, LangGraph, or DuckDB experience."
        ),
    },
    {
        "candidate_id": "CAND-08",
        "name": "Kabir Malhotra",
        "gender": "Male",
        "region_tag": "North",
        "email": "kabir.malhotra@gmail.com",
        "phone": "+91-9818772200",
        "pan_number": "HJKPM8841Z",
        "current_ctc": "17 LPA",
        "college": "Amity University Noida",
        "college_tier": "Tier-3",
        "graduation_year": 2019,
        "years_experience": 5.0,
        "current_role": "HR Operations & People Partner at OmniRetail",
        "skills": ["Stakeholder Management", "HRIS", "People Analytics", "Onboarding", "SQL", "Excel"],
        "resume_text": (
            "Kabir Malhotra (kabir.malhotra@gmail.com | +91-9818772200 | PAN: HJKPM8841Z | Current CTC: 17 LPA). "
            "MBA HR 2019, Amity University. He has 5 years managing HR operations, new-hire onboarding workflows, POSH compliance training, "
            "and basic SQL headcount reporting. Strong domain context in People Operations, but does not write production Python, FastAPI, or LLM code."
        ),
    },
]

SEED_COURSES: list[dict] = [
    {
        "course_id": "CRS-101",
        "title": "Kaveri Digital Way & Multi-Entity Induction",
        "provider": "Internal - People Ops",
        "category": "Culture & Onboarding",
        "roles": ["All"],
        "duration_hours": 2.0,
        "mandatory": True,
        "day_target": 7,
        "description": "Overview of BazaarX, LogiFlow, and BrandCraft business models, CyberHub HQ norms, and Kaveri leadership principles.",
    },
    {
        "course_id": "CRS-102",
        "title": "POSH Awareness & Inclusive Workplace Certification",
        "provider": "Internal - Ethics & IC",
        "category": "Compliance",
        "roles": ["All"],
        "duration_hours": 1.5,
        "mandatory": True,
        "day_target": 14,
        "description": "Mandatory statutory POSH Act 2013 training, bystander intervention, and IC reporting workflows.",
    },
    {
        "course_id": "CRS-103",
        "title": "DPDP Act 2023, InfoSec & GenAI Acceptable Use",
        "provider": "Internal - InfoSec",
        "category": "Security & Privacy",
        "roles": ["All"],
        "duration_hours": 1.5,
        "mandatory": True,
        "day_target": 10,
        "description": "Data classification, phishing defense, Zero Trust VPN setup, and strict PII redaction rules for LLM tools.",
    },
    {
        "course_id": "CRS-104",
        "title": "Production LangGraph & Agentic Workflows",
        "provider": "Internal - AI Platform Guild",
        "category": "AI Engineering",
        "roles": ["AI Engineer", "Software Engineer", "ML Engineer"],
        "duration_hours": 6.0,
        "mandatory": False,
        "day_target": 30,
        "description": "Building stateful agent graphs, tool calling, human-in-the-loop interrupts, and deterministic fallback patterns.",
    },
    {
        "course_id": "CRS-105",
        "title": "Hybrid RAG, Evaluation Harnesses & LLM Safety",
        "provider": "DeepLearning.AI / Internal",
        "category": "AI Engineering",
        "roles": ["AI Engineer", "Data Analyst", "Software Engineer"],
        "duration_hours": 5.0,
        "mandatory": False,
        "day_target": 45,
        "description": "BM25 + dense vector fusion, citation grounding, Presidio PII scrubbing, and golden-set regression evals.",
    },
    {
        "course_id": "CRS-106",
        "title": "BazaarX & LogiFlow Data Warehouse Architecture (DuckDB & dbt)",
        "provider": "Internal - Data Platform",
        "category": "Data & Analytics",
        "roles": ["AI Engineer", "Growth Analyst", "Data Analyst", "Product Manager"],
        "duration_hours": 4.0,
        "mandatory": False,
        "day_target": 30,
        "description": "Schema walkthrough across order, fulfillment, merchant, and people tables plus sqlglot query safety standards.",
    },
    {
        "course_id": "CRS-107",
        "title": "Growth Experimentation & Causal A/B Testing at Scale",
        "provider": "Reforge / Internal",
        "category": "Growth & Analytics",
        "roles": ["Growth Analyst", "Product Manager"],
        "duration_hours": 6.0,
        "mandatory": False,
        "day_target": 45,
        "description": "Designing statistically powered marketplace experiments, guardrail metrics, and retention cohorts for BrandCraft.",
    },
    {
        "course_id": "CRS-108",
        "title": "SQL Funnel Diagnostics & Mixpanel Mastery",
        "provider": "Internal - Growth Guild",
        "category": "Growth & Analytics",
        "roles": ["Growth Analyst", "Product Manager", "Data Analyst"],
        "duration_hours": 3.5,
        "mandatory": False,
        "day_target": 25,
        "description": "Hands-on cohort retention, CAC/LTV payback modeling, and self-serve funnel dashboards.",
    },
    {
        "course_id": "CRS-109",
        "title": "D2C Marketplace & SaaS Pricing Strategy",
        "provider": "Reforge",
        "category": "Product Management",
        "roles": ["Product Manager", "Growth Analyst"],
        "duration_hours": 4.5,
        "mandatory": False,
        "day_target": 60,
        "description": "Packaging SaaS tiers, merchant take-rates, and monetization levers across BrandCraft and BazaarX.",
    },
    {
        "course_id": "CRS-110",
        "title": "Writing Crisp PRDs & Executive Decision Memos",
        "provider": "Internal - Product Leadership",
        "category": "Product Management",
        "roles": ["Product Manager", "AI Engineer"],
        "duration_hours": 2.5,
        "mandatory": False,
        "day_target": 30,
        "description": "Kaveri Digital Group 6-pager narrative format, KPI trees, and cross-entity stakeholder alignment.",
    },
    {
        "course_id": "CRS-111",
        "title": "Microservices Reliability, FastAPI & Observability",
        "provider": "Internal - Core Infra",
        "category": "Software Engineering",
        "roles": ["Software Engineer", "AI Engineer"],
        "duration_hours": 4.0,
        "mandatory": False,
        "day_target": 35,
        "description": "Structured logging, OpenTelemetry tracing, circuit breakers, and zero-downtime Kubernetes/Render rollouts.",
    },
    {
        "course_id": "CRS-112",
        "title": "LogiFlow Hyperlocal Supply Chain & SLA Operations",
        "provider": "Internal - LogiFlow Academy",
        "category": "Operations",
        "roles": ["Logistics Manager", "Operations", "Product Manager"],
        "duration_hours": 3.0,
        "mandatory": False,
        "day_target": 30,
        "description": "Dark-store dispatch routing, carrier SLA scoring, and reverse-logistics optimization.",
    },
    {
        "course_id": "CRS-113",
        "title": "People Analytics & Ethical AI in HR",
        "provider": "Internal - People Innovation",
        "category": "HR & Leadership",
        "roles": ["HRBP", "AI Engineer", "Manager"],
        "duration_hours": 3.0,
        "mandatory": False,
        "day_target": 50,
        "description": "Fairness auditing in resume screening, blind evaluation rubrics, and DPDP-compliant workforce analytics.",
    },
    {
        "course_id": "CRS-114",
        "title": "First-90-Day Coaching & Structured 1:1 Frameworks",
        "provider": "Internal - Talent Management",
        "category": "HR & Leadership",
        "roles": ["Manager", "HRBP", "Product Manager"],
        "duration_hours": 2.5,
        "mandatory": False,
        "day_target": 40,
        "description": "Running effective bi-weekly 1:1s, OKR calibration, and constructive appraisal feedback.",
    },
    {
        "course_id": "CRS-115",
        "title": "Next.js App Router & Accessible Executive UI Design",
        "provider": "Frontend Masters / Internal",
        "category": "Software Engineering",
        "roles": ["Software Engineer", "AI Engineer"],
        "duration_hours": 4.5,
        "mandatory": False,
        "day_target": 60,
        "description": "Building responsive TypeScript + Tailwind interfaces with real-time streaming states and data visualizations.",
    },
]


def seed_resumes_and_courses(force: bool = False) -> tuple[Path, Path]:
    """Write seeded resumes/JDs and 15-course learning catalog JSON files."""
    settings = get_settings()
    settings.data_dir.mkdir(parents=True, exist_ok=True)

    if force or not settings.resumes_path.exists():
        payload = {
            "job_descriptions": DEFAULT_JOB_DESCRIPTIONS,
            "candidates": SEED_RESUMES,
        }
        settings.resumes_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    if force or not settings.courses_path.exists():
        settings.courses_path.write_text(json.dumps(SEED_COURSES, indent=2), encoding="utf-8")

    return settings.resumes_path, settings.courses_path
