"""
============================================================
 JOB & INTERNSHIP FINDER — apne resume ke hisaab se
============================================================
Ye script ye karti hai:
  1. Tumhara resume (PDF ya DOCX) padhti hai
  2. Usme se skills/keywords nikaalti hai
  3. RemoteOK (remote/tech jobs) aur Adzuna India
     (jobs + internships) se matching results dhundhti hai
  4. Sab kuch ek Excel file me save kar deti hai
  5. File ko khud khol deti hai (agar system support kare)

Daily use karne ke liye bas run.bat (Windows) ya run.sh
(Mac/Linux) par double-click karo.
============================================================
"""

import os
import re
import sys
import json
import datetime
from pathlib import Path

import requests
import pandas as pd

# ============================================================
# CONFIG — yaha apni details daalo
# ============================================================

# Tumhare resume ka naam/path. Isi folder me resume rakho.
RESUME_PATH = "resume.pdf"   # ya "resume.docx"

# Adzuna API keys — FREE hai, yaha se lo:
# https://developer.adzuna.com/  (signup karo, "App ID" aur "App Key" milega)
ADZUNA_APP_ID = "PASTE_YOUR_APP_ID_HERE"
ADZUNA_APP_KEY = "PASTE_YOUR_APP_KEY_HERE"

# Kitne top skills ke basis par Adzuna search karni hai
# (zyada number = zyada accurate but zyada time lagega)
TOP_SKILLS_FOR_SEARCH = 5

# Adzuna se har search me kitne results laane hain
RESULTS_PER_SEARCH = 20

# Output folder (isi folder me Excel file banegi)
OUTPUT_DIR = "results"

# ============================================================
# SKILLS DATABASE — resume me se inhe dhundha jaayega
# (zaroorat ho to yaha aur skills add kar sakte ho)
# ============================================================

SKILLS_DB = [
    # Programming languages
    "python", "java", "c++", "c#", "javascript", "typescript", "go", "rust",
    "php", "swift", "kotlin", "r", "scala", "sql", "matlab", "html", "css",
    # Web / App dev
    "react", "angular", "vue", "node.js", "nodejs", "django", "flask",
    "spring boot", "express.js", "next.js", "android", "ios", "flutter",
    "react native",
    # Data / AI
    "machine learning", "deep learning", "data science", "data analysis",
    "pandas", "numpy", "tensorflow", "pytorch", "scikit-learn", "nlp",
    "computer vision", "power bi", "tableau", "excel", "statistics",
    "artificial intelligence", "generative ai", "llm",
    # Cloud / DevOps
    "aws", "azure", "gcp", "docker", "kubernetes", "ci/cd", "jenkins",
    "linux", "git", "github", "terraform",
    # Databases
    "mysql", "postgresql", "mongodb", "redis", "firebase", "oracle",
    # Business / non-tech
    "digital marketing", "seo", "content writing", "graphic design",
    "ui/ux", "figma", "photoshop", "video editing", "sales",
    "business analysis", "project management", "hr", "accounting",
    "finance", "operations", "customer support", "social media marketing",
    # Soft/role keywords
    "internship", "fresher", "software engineer", "developer", "analyst",
    "intern", "trainee", "associate",
]

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; JobFinderBot/1.0)"}


# ============================================================
# STEP 1: Resume padhna
# ============================================================

def extract_resume_text(path: str) -> str:
    path = Path(path)
    if not path.exists():
        print(f"\n❌ Resume nahi mila: '{path}'")
        print("   Is script ke saath waale folder me apna resume rakho,")
        print("   aur CONFIG section me RESUME_PATH sahi karo.\n")
        sys.exit(1)

    ext = path.suffix.lower()
    text = ""

    if ext == ".pdf":
        from pypdf import PdfReader
        reader = PdfReader(str(path))
        for page in reader.pages:
            text += page.extract_text() or ""
    elif ext in (".docx", ".doc"):
        import docx
        doc = docx.Document(str(path))
        text = "\n".join(p.text for p in doc.paragraphs)
    else:
        print(f"❌ Ye file type support nahi hai: {ext} (sirf .pdf ya .docx)")
        sys.exit(1)

    if not text.strip():
        print("⚠️  Resume se text nahi nikal paya (scanned image ho sakta hai).")
        sys.exit(1)

    return text


def extract_skills(text: str) -> list:
    text_lower = text.lower()
    found = []
    for skill in SKILLS_DB:
        # word-boundary match taaki "r" jaisa chhota skill galat match na ho
        pattern = r"(?<![a-zA-Z0-9])" + re.escape(skill) + r"(?![a-zA-Z0-9])"
        if re.search(pattern, text_lower):
            found.append(skill)
    return found


# ============================================================
# STEP 2: RemoteOK se jobs
# ============================================================

def fetch_remoteok(skills: list) -> list:
    print("🔍 RemoteOK se remote/tech jobs dhundh raha hoon...")
    results = []
    try:
        r = requests.get("https://remoteok.com/api", headers=HEADERS, timeout=20)
        r.raise_for_status()
        jobs = r.json()[1:]  # pehla item legal notice hota hai, skip
    except Exception as e:
        print(f"   ⚠️  RemoteOK se data nahi mil paya: {e}")
        return results

    for job in jobs:
        tags = [str(t).lower() for t in job.get("tags", [])]
        position = str(job.get("position", "")).lower()
        blob = position + " " + " ".join(tags)

        matched = [s for s in skills if s in blob]
        if not matched:
            continue

        results.append({
            "Title": job.get("position", ""),
            "Company": job.get("company", ""),
            "Location": job.get("location", "Remote") or "Remote",
            "Type": "Remote Job",
            "Matched Skills": ", ".join(sorted(set(matched))),
            "Match Score": len(set(matched)),
            "Posted": job.get("date", "")[:10] if job.get("date") else "",
            "URL": job.get("url", ""),
            "Source": "RemoteOK",
        })

    print(f"   ✅ {len(results)} matching remote jobs mile")
    return results


# ============================================================
# STEP 3: Adzuna India se jobs + internships
# ============================================================

def fetch_adzuna(query: str, skills: list, what_extra: str = "") -> list:
    if ADZUNA_APP_ID.startswith("PASTE_") or ADZUNA_APP_KEY.startswith("PASTE_"):
        return []

    url = "https://api.adzuna.com/v1/api/jobs/in/search/1"
    params = {
        "app_id": ADZUNA_APP_ID,
        "app_key": ADZUNA_APP_KEY,
        "results_per_page": RESULTS_PER_SEARCH,
        "what": f"{query} {what_extra}".strip(),
        "content-type": "application/json",
    }
    results = []
    try:
        r = requests.get(url, params=params, timeout=20)
        r.raise_for_status()
        data = r.json()
    except Exception as e:
        print(f"   ⚠️  Adzuna search '{query}' fail hua: {e}")
        return results

    for job in data.get("results", []):
        title = job.get("title", "")
        desc = job.get("description", "")
        blob = (title + " " + desc).lower()
        matched = [s for s in skills if s in blob]

        results.append({
            "Title": title,
            "Company": (job.get("company") or {}).get("display_name", ""),
            "Location": (job.get("location") or {}).get("display_name", ""),
            "Type": "Internship" if "intern" in what_extra else "Job",
            "Matched Skills": ", ".join(sorted(set(matched))) if matched else query,
            "Match Score": len(set(matched)) if matched else 1,
            "Posted": (job.get("created", "") or "")[:10],
            "URL": job.get("redirect_url", ""),
            "Source": "Adzuna",
        })

    return results


def fetch_adzuna_all(skills: list) -> list:
    if ADZUNA_APP_ID.startswith("PASTE_") or ADZUNA_APP_KEY.startswith("PASTE_"):
        print("\n⚠️  Adzuna API key set nahi hai, isliye Adzuna (India jobs +")
        print("   internships) skip ho raha hai. Free key yaha se lo aur")
        print("   CONFIG section me daalo: https://developer.adzuna.com/\n")
        return []

    print("🔍 Adzuna India se jobs & internships dhundh raha hoon...")
    all_results = []
    top_skills = skills[:TOP_SKILLS_FOR_SEARCH] if skills else ["fresher"]

    for skill in top_skills:
        all_results.extend(fetch_adzuna(skill, skills))          # normal jobs
        all_results.extend(fetch_adzuna(skill, skills, "intern")) # internships

    print(f"   ✅ {len(all_results)} matching results Adzuna se mile")
    return all_results


# ============================================================
# STEP 4: Combine, dedupe, rank
# ============================================================

def build_final_list(all_jobs: list) -> pd.DataFrame:
    if not all_jobs:
        return pd.DataFrame(columns=[
            "Title", "Company", "Location", "Type", "Match Score",
            "Matched Skills", "Posted", "Source", "URL"
        ])

    df = pd.DataFrame(all_jobs)
    df.drop_duplicates(subset=["URL"], inplace=True)
    df.sort_values(by="Match Score", ascending=False, inplace=True)
    df.reset_index(drop=True, inplace=True)
    cols = ["Title", "Company", "Location", "Type", "Match Score",
            "Matched Skills", "Posted", "Source", "URL"]
    return df[cols]


# ============================================================
# STEP 5: Excel me save karna
# ============================================================

def save_to_excel(df: pd.DataFrame) -> str:
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    today = datetime.date.today().isoformat()
    filepath = os.path.join(OUTPUT_DIR, f"jobs_{today}.xlsx")

    with pd.ExcelWriter(filepath, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Matches")
        ws = writer.sheets["Matches"]
        # column width auto-adjust (roughly)
        for i, col in enumerate(df.columns, start=1):
            max_len = max([len(str(col))] + [len(str(v)) for v in df[col].astype(str)])
            ws.column_dimensions[chr(64 + i) if i <= 26 else "A"].width = min(max_len + 3, 60)

    return filepath


def try_open_file(filepath: str):
    try:
        if sys.platform.startswith("win"):
            os.startfile(filepath)  # type: ignore
        elif sys.platform == "darwin":
            os.system(f'open "{filepath}"')
        else:
            os.system(f'xdg-open "{filepath}"')
    except Exception:
        pass


# ============================================================
# MAIN
# ============================================================

def main():
    print("=" * 60)
    print(" JOB & INTERNSHIP FINDER")
    print("=" * 60)

    text = extract_resume_text(RESUME_PATH)
    skills = extract_skills(text)

    if skills:
        print(f"\n📄 Resume se ye skills/keywords mile ({len(skills)}):")
        print("   " + ", ".join(skills))
    else:
        print("\n⚠️  Resume se koi known skill match nahi hui, generic search hoga.")

    all_jobs = []
    all_jobs.extend(fetch_remoteok(skills))
    all_jobs.extend(fetch_adzuna_all(skills))

    df = build_final_list(all_jobs)

    if df.empty:
        print("\n😕 Koi matching job/internship nahi mila aaj. Kal phir try karo.")
        return

    filepath = save_to_excel(df)
    print(f"\n✅ Total {len(df)} jobs/internships mile.")
    print(f"📁 Result save ho gaya: {filepath}")
    print("\n🔝 Top 5 matches:")
    for _, row in df.head(5).iterrows():
        print(f"   • {row['Title']} @ {row['Company']} ({row['Type']}, score {row['Match Score']})")

    try_open_file(filepath)


if __name__ == "__main__":
    main()
