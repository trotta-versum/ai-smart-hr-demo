import streamlit as st
import pandas as pd
from pypdf import PdfReader
from docx import Document

st.set_page_config(page_title="AI Powered Smart HR", layout="wide")

# -----------------------------
# FUNZIONI LETTURA FILE
# -----------------------------
def extract_text_from_pdf(uploaded_file):
    text = ""
    pdf = PdfReader(uploaded_file)
    for page in pdf.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    return text

def extract_text_from_docx(uploaded_file):
    doc = Document(uploaded_file)
    return "\n".join([p.text for p in doc.paragraphs])

def extract_text(uploaded_file):
    file_name = uploaded_file.name.lower()

    if file_name.endswith(".pdf"):
        return extract_text_from_pdf(uploaded_file)
    elif file_name.endswith(".docx"):
        return extract_text_from_docx(uploaded_file)
    elif file_name.endswith(".txt"):
        return uploaded_file.read().decode("utf-8", errors="ignore")
    else:
        return ""

# -----------------------------
# DATABASE SEMPLICE SKILL/CORSI
# -----------------------------
skill_catalog = {
    "microsoft dynamics 365": {
        "aliases": ["dynamics 365", "microsoft dynamics", "d365"],
        "course": "Corso Microsoft Dynamics 365 Finance & Operations",
        "market_weight": 3,
    },
    "azure devops": {
        "aliases": ["azure devops", "devops"],
        "course": "Corso Azure DevOps e CI/CD",
        "market_weight": 3,
    },
    ".net": {
        "aliases": [".net", "dotnet", "c#"],
        "course": "Corso sviluppo .NET",
        "market_weight": 2,
    },
    "x++": {
        "aliases": ["x++", "xpp"],
        "course": "Training sviluppo X++ per Dynamics",
        "market_weight": 3,
    },
    "visual studio": {
        "aliases": ["visual studio"],
        "course": "Laboratorio Visual Studio per sviluppo enterprise",
        "market_weight": 2,
    },
    "testing": {
        "aliases": ["testing", "test", "debug", "debugging"],
        "course": "Corso testing e debugging avanzato",
        "market_weight": 2,
    },
    "problem solving": {
        "aliases": ["problem solving"],
        "course": "Workshop di problem solving applicato",
        "market_weight": 1,
    },
    "comunicazione": {
        "aliases": ["comunicazione", "communication"],
        "course": "Corso comunicazione professionale e consulenziale",
        "market_weight": 1,
    },
    "teamwork": {
        "aliases": ["teamwork", "lavoro in team", "team work"],
        "course": "Workshop collaborazione e teamwork",
        "market_weight": 1,
    },
    "inglese": {
        "aliases": ["inglese", "english"],
        "course": "Business English per contesti consulenziali",
        "market_weight": 1,
    },
}

# -----------------------------
# ESTRAZIONE SKILL DA TESTO
# -----------------------------
def find_skills_in_text(text, catalog):
    text_lower = text.lower()
    found = []

    for skill, info in catalog.items():
        aliases = info["aliases"]
        if any(alias in text_lower for alias in aliases):
            found.append(skill)

    return found

# -----------------------------
# ESTRAZIONE SKILL RICHIESTE DALLA JOB DESCRIPTION
# -----------------------------
def find_required_skills(job_description, catalog):
    return find_skills_in_text(job_description, catalog)

# -----------------------------
# VALUTAZIONE CANDIDATO
# -----------------------------
def evaluate_candidate(cv_text, required_skills, catalog, company_focus=None):
    found_skills = find_skills_in_text(cv_text, catalog)
    missing_skills = [skill for skill in required_skills if skill not in found_skills]

    if required_skills:
        skill_match_score = round((len(found_skills) / len(required_skills)) * 100)
    else:
        skill_match_score = 0

    # Coerenza consulenziale: controlliamo soft skill chiave per Deloitte
    consulting_skills = ["comunicazione", "problem solving", "teamwork", "inglese"]
    consulting_found = [s for s in consulting_skills if s in found_skills]
    consulting_score = round((len(consulting_found) / len(consulting_skills)) * 100)

    # Trend di mercato: peso delle skill mancanti
    missing_market_weight = sum(catalog[s]["market_weight"] for s in missing_skills if s in catalog)

    # Stato del profilo
    if skill_match_score >= 80 and consulting_score >= 50:
        status = "Profilo coerente"
    elif skill_match_score >= 55:
        status = "Profilo promettente con gap formativo"
    else:
        status = "Profilo da sviluppare"

    # Corsi suggeriti
    suggested_courses = []
    for skill in missing_skills:
        course = catalog[skill]["course"]
        if course not in suggested_courses:
            suggested_courses.append(course)

    # Priorità fabbisogno aziendale/mercato
    if missing_market_weight >= 7:
        priority = "Alta priorità di upskilling"
    elif missing_market_weight >= 4:
        priority = "Media priorità di upskilling"
    else:
        priority = "Bassa priorità di upskilling"

    return {
        "found_skills": found_skills,
        "missing_skills": missing_skills,
        "skill_match_score": skill_match_score,
        "consulting_score": consulting_score,
        "status": status,
        "suggested_courses": suggested_courses,
        "priority": priority,
    }

# -----------------------------
# INTERFACCIA
# -----------------------------
st.title("AI Powered Smart HR – Analisi multi-CV")
st.write("Carica più CV e confrontali con una job description per ottenere stato del profilo, gap competenze e suggerimenti formativi.")

st.subheader("1️⃣ Inserisci la Job Description")
job_description = st.text_area(
    "Incolla qui la descrizione del ruolo",
    height=250,
    placeholder="Incolla qui l'annuncio di lavoro..."
)

st.subheader("2️⃣ Carica uno o più CV")
uploaded_files = st.file_uploader(
    "Carica CV in PDF, DOCX o TXT",
    type=["pdf", "docx", "txt"],
    accept_multiple_files=True
)

if not job_description:
    st.info("Inserisci la job description per iniziare.")
elif not uploaded_files:
    st.info("Carica almeno un CV per avviare l'analisi.")
else:
    required_skills = find_required_skills(job_description, skill_catalog)

    st.subheader("3️⃣ Skill richieste individuate")
    if required_skills:
        st.success(", ".join(required_skills))
    else:
        st.warning("Non sono riuscito a individuare skill note nella job description. Puoi aggiungere termini come Azure DevOps, Dynamics 365, X++, testing, teamwork...")

    results = []

    for uploaded_file in uploaded_files:
        cv_text = extract_text(uploaded_file)

        if not cv_text.strip():
            results.append({
                "CV": uploaded_file.name,
                "Score tecnico": 0,
                "Score consulenziale": 0,
                "Stato": "File non leggibile",
                "Skill trovate": "",
                "Skill mancanti": "",
                "Corsi suggeriti": "",
                "Priorità": "N/D"
            })
            continue

        evaluation = evaluate_candidate(
            cv_text=cv_text,
            required_skills=required_skills,
            catalog=skill_catalog,
            company_focus="Deloitte"
        )

        results.append({
            "CV": uploaded_file.name,
            "Score tecnico": evaluation["skill_match_score"],
            "Score consulenziale": evaluation["consulting_score"],
            "Stato": evaluation["status"],
            "Skill trovate": ", ".join(evaluation["found_skills"]) if evaluation["found_skills"] else "Nessuna skill rilevata",
            "Skill mancanti": ", ".join(evaluation["missing_skills"]) if evaluation["missing_skills"] else "Nessuna",
            "Corsi suggeriti": " | ".join(evaluation["suggested_courses"]) if evaluation["suggested_courses"] else "Nessuno",
            "Priorità": evaluation["priority"]
        })

    df = pd.DataFrame(results)

    st.subheader("4️⃣ Risultati comparativi")
    st.dataframe(df, use_container_width=True)

    st.subheader("5️⃣ Dettaglio per candidato")
    for _, row in df.iterrows():
        with st.expander(f"📄 {row['CV']} — {row['Stato']}"):
            col1, col2 = st.columns(2)

            with col1:
                st.metric("Score tecnico", f"{row['Score tecnico']}%")
                st.metric("Score consulenziale", f"{row['Score consulenziale']}%")
                st.write("**Skill trovate:**")
                st.write(row["Skill trovate"])

            with col2:
                st.write("**Skill mancanti:**")
                st.write(row["Skill mancanti"])
                st.write("**Priorità:**")
                st.write(row["Priorità"])

            st.write("**Corsi suggeriti:**")
            st.write(row["Corsi suggeriti"])

    st.subheader("6️⃣ Lettura strategica")
    st.info(
        "Questa demo confronta i CV con il fabbisogno espresso dalla job description, "
        "stima il gap di competenze e suggerisce percorsi di upskilling. "
        "Può essere usata come base per screening, talent development e supporto decisionale HR."
    )




