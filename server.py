import re
from datetime import datetime, time, timedelta
from fastmcp import FastMCP
import requests
from bs4 import BeautifulSoup

from connect_server import cookie_for
from connect_server import get_cookie

mcp = FastMCP("hub_mcp")

# p1 → p2 → e1 → e2 → e3 → e4, each one academic year apart
STAGE_ORDER = {"p1": 0, "p2": 1, "e1": 2, "e2": 3, "e3": 4, "e4": 5}


# ---------- subjects catalogue (module level so other tools can reuse it) ----------

SUBJECTS = {
    "P1_S1": [
        {"subject_code": "BS117", "subject_name": "Environmental Education",
         "department": "CSE", "regulation": "PUC", "year": 1, "semester": 1,
         "aliases": ["Environmental Education", "EE"]},
        {"subject_code": "CS116", "subject_name": "Information Technology",
         "department": "CSE", "regulation": "PUC", "year": 1, "semester": 1,
         "aliases": ["IT", "Information Technology"]},
        {"subject_code": "CY115", "subject_name": "Chemistry",
         "department": "CSE", "regulation": "PUC", "year": 1, "semester": 1,
         "aliases": ["Chemistry"]},
        {"subject_code": "EN111", "subject_name": "English",
         "department": "CSE", "regulation": "PUC", "year": 1, "semester": 1,
         "aliases": ["English"]},
        {"subject_code": "MA113", "subject_name": "Mathematics",
         "department": "CSE", "regulation": "PUC", "year": 1, "semester": 1,
         "aliases": ["Maths", "Mathematics"]},
        {"subject_code": "PH114", "subject_name": "Physics",
         "department": "CSE", "regulation": "PUC", "year": 1, "semester": 1,
         "aliases": ["Physics"]},
        {"subject_code": "TE112", "subject_name": "Telugu",
         "department": "CSE", "regulation": "PUC", "year": 1, "semester": 1,
         "aliases": ["Telugu"]},
    ],

    "P2_S2": [
        {"subject_code": "BS127", "subject_name": "Environmental Education",
         "department": "CSE", "regulation": "PUC", "year": 2, "semester": 2,
         "aliases": ["Environmental Education", "EE"]},
        {"subject_code": "CS126", "subject_name": "Information Technology",
         "department": "CSE", "regulation": "PUC", "year": 2, "semester": 2,
         "aliases": ["IT", "Information Technology"]},
        {"subject_code": "CY125", "subject_name": "Chemistry",
         "department": "CSE", "regulation": "PUC", "year": 2, "semester": 2,
         "aliases": ["Chemistry"]},
        {"subject_code": "CY701", "subject_name": "Chemistry Lab",
         "department": "CSE", "regulation": "PUC", "year": 2, "semester": 2,
         "aliases": ["Chemistry Laboratory", "Chemistry Lab"]},
        {"subject_code": "EN121", "subject_name": "English",
         "department": "CSE", "regulation": "PUC", "year": 2, "semester": 2,
         "aliases": ["English"]},
        {"subject_code": "MA123", "subject_name": "Mathematics",
         "department": "CSE", "regulation": "PUC", "year": 2, "semester": 2,
         "aliases": ["Maths", "Mathematics"]},
        {"subject_code": "PH124", "subject_name": "Physics",
         "department": "CSE", "regulation": "PUC", "year": 2, "semester": 2,
         "aliases": ["Physics"]},
        {"subject_code": "PH701", "subject_name": "Physics Lab",
         "department": "CSE", "regulation": "PUC", "year": 2, "semester": 2,
         "aliases": ["Physics Laboratory", "Physics Lab"]},
        {"subject_code": "TE122", "subject_name": "Telugu",
         "department": "CSE", "regulation": "PUC", "year": 2, "semester": 2,
         "aliases": ["Telugu"]},
    ],

    "E1_S1": [
        {"subject_code": "BM1105", "subject_name": "Constitution of India",
         "department": "CSE", "regulation": "R22", "year": 1, "semester": 1,
         "aliases": ["Indian Constitution", "Constitution"]},
        {"subject_code": "CS1101", "subject_name": "Programming for Problem Solving",
         "department": "CSE", "regulation": "R22", "year": 1, "semester": 1,
         "aliases": ["PPS", "Programming", "Problem Solving"]},
        {"subject_code": "CS1701", "subject_name": "Programming for Problem Solving Lab",
         "department": "CSE", "regulation": "R22", "year": 1, "semester": 1,
         "aliases": ["PPS Lab", "Programming Lab"]},
        {"subject_code": "CY1101", "subject_name": "Engineering Chemistry",
         "department": "CSE", "regulation": "R22", "year": 1, "semester": 1,
         "aliases": ["Chemistry", "Engineering Chemistry"]},
        {"subject_code": "CY1701", "subject_name": "Engineering Chemistry Lab",
         "department": "CSE", "regulation": "R22", "year": 1, "semester": 1,
         "aliases": ["Chemistry Lab", "Engineering Chemistry Lab"]},
        {"subject_code": "MA1102", "subject_name": "Discrete Mathematics",
         "department": "CSE", "regulation": "R22", "year": 1, "semester": 1,
         "aliases": ["DM", "Discrete Maths"]},
        {"subject_code": "MA1103", "subject_name": "Linear Algebra and Calculus",
         "department": "CSE", "regulation": "R22", "year": 1, "semester": 1,
         "aliases": ["Linear Algebra", "Calculus"]},
        {"subject_code": "ME1703", "subject_name": "Engineering Workshop",
         "department": "CSE", "regulation": "R22", "year": 1, "semester": 1,
         "aliases": ["Workshop", "Engineering Workshop"]},
    ],

    "E1_S2": [
        {"subject_code": "BS1201", "subject_name": "Environmental Science",
         "department": "CSE", "regulation": "R22", "year": 1, "semester": 2,
         "aliases": ["EVS", "Environmental Science"]},
        {"subject_code": "CS1201", "subject_name": "Data Structures and Algorithms",
         "department": "CSE", "regulation": "R22", "year": 1, "semester": 2,
         "aliases": ["DSA", "Data Structures", "Algorithms"]},
        {"subject_code": "CS1801", "subject_name": "Data Structures and Algorithms Lab",
         "department": "CSE", "regulation": "R22", "year": 1, "semester": 2,
         "aliases": ["DSA Lab", "Data Structures Lab"]},
        {"subject_code": "EE1202", "subject_name": "Basic Electrical and Electronics Engineering",
         "department": "CSE", "regulation": "R22", "year": 1, "semester": 2,
         "aliases": ["BEEE", "Basic Electrical", "Electrical and Electronics"]},
        {"subject_code": "EE1802", "subject_name": "Basic Electrical and Electronics Engineering Lab",
         "department": "CSE", "regulation": "R22", "year": 1, "semester": 2,
         "aliases": ["BEEE Lab", "Electrical Lab"]},
        {"subject_code": "HS1201", "subject_name": "English",
         "department": "CSE", "regulation": "R22", "year": 1, "semester": 2,
         "aliases": ["English"]},
        {"subject_code": "HS1801", "subject_name": "English Lab",
         "department": "CSE", "regulation": "R22", "year": 1, "semester": 2,
         "aliases": ["English Laboratory"]},
        {"subject_code": "MA1201", "subject_name": "Differential Equations and Vector Calculus",
         "department": "CSE", "regulation": "R22", "year": 1, "semester": 2,
         "aliases": ["Differential Equations", "Vector Calculus", "Maths"]},
        {"subject_code": "PH1201", "subject_name": "Engineering Physics",
         "department": "CSE", "regulation": "R22", "year": 1, "semester": 2,
         "aliases": ["Physics", "Engineering Physics"]},
        {"subject_code": "PH1801", "subject_name": "Engineering Physics Lab",
         "department": "CSE", "regulation": "R22", "year": 1, "semester": 2,
         "aliases": ["Physics Lab", "Engineering Physics Lab"]},
    ],

    "E2_S1": [
        {"subject_code": "BM2101", "subject_name": "Managerial Economics and Financial Analysis",
         "department": "CSE", "regulation": "R22", "year": 2, "semester": 1,
         "aliases": ["MEFA", "Managerial Economics", "Financial Analysis"]},
        {"subject_code": "CS2101", "subject_name": "Database Management System",
         "department": "CSE", "regulation": "R22", "year": 2, "semester": 1,
         "aliases": ["DBMS", "Database", "Database Management"]},
        {"subject_code": "CS2102", "subject_name": "Object Oriented Programming Structures through Java",
         "department": "CSE", "regulation": "R22", "year": 2, "semester": 1,
         "aliases": ["OOPS", "Java", "OOP through Java"]},
        {"subject_code": "CS2103", "subject_name": "Computer Organization and Architecture",
         "department": "CSE", "regulation": "R22", "year": 2, "semester": 1,
         "aliases": ["COA", "Computer Organization", "Computer Architecture"]},
        {"subject_code": "CS2701", "subject_name": "Database Management System Lab",
         "department": "CSE", "regulation": "R22", "year": 2, "semester": 1,
         "aliases": ["DBMS Lab", "Database Lab"]},
        {"subject_code": "CS2702", "subject_name": "Object Oriented Programming Structures through Java Lab",
         "department": "CSE", "regulation": "R22", "year": 2, "semester": 1,
         "aliases": ["OOPS Lab", "Java Lab"]},
        {"subject_code": "EC2105", "subject_name": "Digital Electronic Circuits",
         "department": "CSE", "regulation": "R22", "year": 2, "semester": 1,
         "aliases": ["DEC", "Digital Electronics"]},
        {"subject_code": "EC2702", "subject_name": "Digital Electronic Circuits Lab",
         "department": "CSE", "regulation": "R22", "year": 2, "semester": 1,
         "aliases": ["DEC Lab", "Digital Electronics Lab"]},
        {"subject_code": "HS2101", "subject_name": "Essence of Indian Traditional Knowledge",
         "department": "CSE", "regulation": "R22", "year": 2, "semester": 1,
         "aliases": ["EITK", "Indian Traditional Knowledge"]},
    ],

    "E2_S2": [
        {"subject_code": "CE2804", "subject_name": "Engineering Graphics",
         "department": "CSE", "regulation": "R22", "year": 2, "semester": 2,
         "aliases": ["EG", "Engineering Drawing", "Graphics"]},
        {"subject_code": "CS2201", "subject_name": "Web Technologies",
         "department": "CSE", "regulation": "R22", "year": 2, "semester": 2,
         "aliases": ["WT", "Web Tech", "Web Development"]},
        {"subject_code": "CS2202", "subject_name": "Operating System",
         "department": "CSE", "regulation": "R22", "year": 2, "semester": 2,
         "aliases": ["OS", "Operating Systems"]},
        {"subject_code": "CS2203", "subject_name": "Design and Analysis of Algorithms",
         "department": "CSE", "regulation": "R22", "year": 2, "semester": 2,
         "aliases": ["DAA", "Algorithms"]},
        {"subject_code": "CS2801", "subject_name": "Web Technologies Lab",
         "department": "CSE", "regulation": "R22", "year": 2, "semester": 2,
         "aliases": ["WT Lab", "Web Tech Lab"]},
        {"subject_code": "CS2802", "subject_name": "IT Workshop",
         "department": "CSE", "regulation": "R22", "year": 2, "semester": 2,
         "aliases": ["IT Workshop", "Workshop"]},
        {"subject_code": "CS2803", "subject_name": "Design and Analysis of Algorithms Lab",
         "department": "CSE", "regulation": "R22", "year": 2, "semester": 2,
         "aliases": ["DAA Lab", "Algorithms Lab"]},
        {"subject_code": "MA2202", "subject_name": "Probability and Statistics",
         "department": "CSE", "regulation": "R22", "year": 2, "semester": 2,
         "aliases": ["Probability", "Statistics", "P&S"]},
    ],

    "E3_S1": [
        {"subject_code": "BM3102", "subject_name": "Fundamentals of Management for Engineers",
         "department": "CSE", "regulation": "R22", "year": 3, "semester": 1,
         "aliases": ["FME", "FOME", "Management for Engineers"]},
        {"subject_code": "CS3101", "subject_name": "Computer Networks",
         "department": "CSE", "regulation": "R22", "year": 3, "semester": 1,
         "aliases": ["CN", "Computer Networking", "Networks"]},
        {"subject_code": "CS3102", "subject_name": "Cloud Computing",
         "department": "CSE", "regulation": "R22", "year": 3, "semester": 1,
         "aliases": ["CC", "Cloud"]},
        {"subject_code": "CS3103", "subject_name": "Artificial Intelligence",
         "department": "CSE", "regulation": "R22", "year": 3, "semester": 1,
         "aliases": ["AI", "Artificial Intelligence"]},
        {"subject_code": "CS3104", "subject_name": "Software Engineering",
         "department": "CSE", "regulation": "R22", "year": 3, "semester": 1,
         "aliases": ["SE", "Software Engineering"]},
        {"subject_code": "CS3113", "subject_name": "Data Analytics",
         "department": "CSE", "regulation": "R22", "year": 3, "semester": 1,
         "aliases": ["DA", "Data Analysis", "Analytics"]},
        {"subject_code": "CS3701", "subject_name": "Computer Networks Lab",
         "department": "CSE", "regulation": "R22", "year": 3, "semester": 1,
         "aliases": ["CN Lab", "Networks Lab"]},
        {"subject_code": "CS3702", "subject_name": "Cloud Computing Lab",
         "department": "CSE", "regulation": "R22", "year": 3, "semester": 1,
         "aliases": ["CC Lab", "Cloud Lab"]},
        {"subject_code": "CS3901", "subject_name": "Mini Project-I",
         "department": "CSE", "regulation": "R22", "year": 3, "semester": 1,
         "aliases": ["Mini Project 1", "Mini Project"]},
        {"subject_code": "HS3101", "subject_name": "Corporate Communications",
         "department": "CSE", "regulation": "R22", "year": 3, "semester": 1,
         "aliases": ["CC", "Corporate Communication"]},
    ],

    "E3_S2": [
        {"subject_code": "CS3201", "subject_name": "DevOps",
         "department": "CSE", "regulation": "R22", "year": 3, "semester": 2,
         "aliases": ["Dev Ops"]},
        {"subject_code": "CS3202", "subject_name": "Machine Learning",
         "department": "CSE", "regulation": "R22", "year": 3, "semester": 2,
         "aliases": ["ML", "Machine Learning"]},
        {"subject_code": "CS3203", "subject_name": "Automata Theory and Compiler Design",
         "department": "CSE", "regulation": "R22", "year": 3, "semester": 2,
         "aliases": ["ATCD", "Automata", "Compiler Design", "TOC"]},
        {"subject_code": "CS3221", "subject_name": "Natural Computing",
         "department": "CSE", "regulation": "R22", "year": 3, "semester": 2,
         "aliases": ["Natural Computing", "NC"]},
        {"subject_code": "CS3235", "subject_name": "Information Retrieval",
         "department": "CSE", "regulation": "R22", "year": 3, "semester": 2,
         "aliases": ["IR", "IPR", "Information Retrieval"]},
        {"subject_code": "CS3801", "subject_name": "DevOps Lab",
         "department": "CSE", "regulation": "R22", "year": 3, "semester": 2,
         "aliases": ["DevOps Laboratory", "DevOps Lab"]},
        {"subject_code": "CS3802", "subject_name": "Machine Learning Lab",
         "department": "CSE", "regulation": "R22", "year": 3, "semester": 2,
         "aliases": ["ML Lab", "Machine Learning Laboratory"]},
        {"subject_code": "CS3902", "subject_name": "Mini Project-II",
         "department": "CSE", "regulation": "R22", "year": 3, "semester": 2,
         "aliases": ["Mini Project 2", "Mini Project"]},
        {"subject_code": "EC3203", "subject_name": "Introduction to Internet of Things",
         "department": "CSE", "regulation": "R22", "year": 3, "semester": 2,
         "aliases": ["IoT", "Internet of Things"]},
        {"subject_code": "HS3202", "subject_name": "Soft Skills",
         "department": "CSE", "regulation": "R22", "year": 3, "semester": 2,
         "aliases": ["Soft Skills"]},
    ],

    "E4_S1": [
        {"subject_code": "CS4101", "subject_name": "Cryptography and Network Security",
         "department": "CSE", "regulation": "R22", "year": 4, "semester": 1,
         "aliases": ["CNS", "Cryptography", "Network Security"]},
        {"subject_code": "BM4106", "subject_name": "Intellectual Property Rights",
         "department": "CSE", "regulation": "R22", "year": 4, "semester": 1,
         "aliases": ["IPR", "Intellectual Property"]},
        {"subject_code": "CS4144", "subject_name": "Natural Language Processing with Deep Learning",
         "department": "CSE", "regulation": "R22", "year": 4, "semester": 1,
         "aliases": ["NLP", "NLP with Deep Learning", "Natural Language Processing"]},
        {"subject_code": "CS4154", "subject_name": "Software Testing Methodologies",
         "department": "CSE", "regulation": "R22", "year": 4, "semester": 1,
         "aliases": ["STM", "Software Testing", "Testing Methodologies"]},
        {"subject_code": "BS4304", "subject_name": "Biomedical Engineering",
         "department": "CSE", "regulation": "R22", "year": 4, "semester": 1,
         "aliases": ["Biomedical", "Biomedical Engineering"]},
    ],
}

# code -> official name, built ONCE from the catalogue above.
_CODE_TO_NAME = {s["subject_code"]: s["subject_name"]
                 for term in SUBJECTS.values() for s in term}


def _name_for(code: str) -> str:
    """Official subject name for a code; falls back to the code itself if unknown."""
    return _CODE_TO_NAME.get(code, code)


# ---------- shared helpers ----------

def _fetch(path, params=None):
    """Fetch a Hub page with the stored cookie. Returns (soup, error)."""
    cookie = get_cookie()
    r = requests.get(
        "https://hub.rgukt.ac.in" + path,
        params=params,
        headers={"Cookie": cookie, "User-Agent": "Mozilla/5.0"},
        timeout=20,
    )
    if "Sign In" in r.text[:3000] or r.status_code in (401, 403):
        return None, "Session expired - please reconnect (log in to the Hub again)."
    return BeautifulSoup(r.text, "html.parser"), None


def _tables(soup):
    """Extract every table on the page as a list of row-dicts (or row-lists)."""
    out = []
    for table in soup.select("table"):
        headers = [th.get_text(" ", strip=True) for th in table.select("th")]
        rows = []
        for tr in table.select("tbody tr"):
            cells = [td.get_text(" ", strip=True) for td in tr.find_all("td")]
            if cells:
                rows.append(dict(zip(headers, cells)) if headers else cells)
        if rows:
            out.append(rows)
    return out


def _ay_compact(start):
    """2026 -> '2627' (academic year 2026-27 in the MT code format)."""
    return f"{str(start)[2:]}{str(start + 1)[2:]}"


def resolve_stage(stage: str):
    """Convert a stage like 'e2' into its academic-year start (e.g. 2024).
    Uses get_academic_details only (no extra attendance fetch).
    Returns (year_start, error)."""
    stage = stage.lower().strip()
    details = get_academic_details()
    if isinstance(details, dict) and details.get("error"):
        return None, details["error"]
    cur_stage = (details.get("year") or "").lower().strip()      # e.g. "e4"
    anchor = details.get("academic_year_start")                  # e.g. 2026
    if stage not in STAGE_ORDER or cur_stage not in STAGE_ORDER:
        return None, f"Unknown stage (asked '{stage}', current '{cur_stage}')."
    if not anchor:
        return None, "Could not read current academic year."
    return anchor - (STAGE_ORDER[cur_stage] - STAGE_ORDER[stage]), None


def _overall_attendance_percent():
    """Return (percent, error). Reads the current-semester overall attendance."""
    soup, err = _fetch("/hub/student/attendance")
    if err:
        return None, err
    el = soup.select_one(".hub-stat .display-6")
    if not el:
        return None, "Could not read overall attendance from the page."
    try:
        return float(el.get_text(strip=True).replace("%", "").strip()), None
    except ValueError:
        return None, "Could not parse the attendance percentage."


def _has_pending_outpass():
    """Return (bool, error). True if there is already a pending/awaiting outpass."""
    soup, err = _fetch("/hub/outpass/index")
    if err:
        return None, err
    table = soup.select_one("table")
    if not table:
        return False, None
    for tr in table.select("tbody tr"):
        tds = tr.find_all("td")
        if not tds:
            continue
        status = tds[-1].get_text(" ", strip=True).lower()
        if any(w in status for w in ("pending", "applied", "await", "progress")):
            return True, None
    return False, None


# ---------- attendance ----------

@mcp.tool()
def attendance_summary(term: str | None = None, stage: str | None = None,
                       semester: int | None = None, year: int | None = None) -> str:
    """Per-subject attendance for a semester.

    Returns one line PER SUBJECT: subject code, class hours, attendance
    percentage and the portal's own status note.

    Pick the semester in ONE of these ways:
    - PREFERRED: pass `term` exactly as get_subjects returns it, e.g. 'e2_s1'.
      So for "DBMS attendance": get_subjects -> term 'e2_s1' -> call
      attendance_summary(term='e2_s1'). The year is resolved for you.
    - or stage ('e2', 'e4', 'p1') + semester (1 or 2)
    - or year (academic-year START, e.g. 2024) + semester (1 or 2)
    - nothing = current semester.

    Do NOT call this with no arguments when asked about a specific past
    subject - that only returns the CURRENT semester.

    IMPORTANT: the portal only keeps attendance for SOME semesters. If the
    requested one is not available, this returns a clear message that lists the
    semesters that ARE available - relay that message, do NOT retry.
    """
    # Accept a term like 'e2_s1' from get_subjects and split it into stage+sem.
    if term:
        m = re.match(r"\s*([pe][1-4])[_\-\s]*s?\s*([12])\s*$", term.lower())
        if m:
            stage, semester = m.group(1), int(m.group(2))

    # A stage ('e2') resolves to its academic-year start (e.g. 2024) via the profile.
    if stage and semester and not year:
        start, err = resolve_stage(stage)
        if err:
            return err
        year = start

    cookie = get_cookie()          # no ID needed - grabs your stored cookie
    want = f"ay{year}-{str(year + 1)[-2:]}_s{semester}" if (year and semester) else None

    r = requests.get("https://hub.rgukt.ac.in/hub/student/attendance",
                     params={"sem": want} if want else None,
                     headers={"Cookie": cookie, "User-Agent": "Mozilla/5.0"},
                     timeout=20)

    if "Sign In" in r.text[:3000] or r.status_code in (401, 403):
        return "Session expired - please reconnect (log in to the Hub again)."

    soup = BeautifulSoup(r.text, "html.parser")

    # The <select name="sem"> dropdown is the source of truth for which
    # semesters the portal actually has attendance for.
    available = [o.get("value") for o in soup.select('select[name="sem"] option') if o.get("value")]

    # Asked for a semester the portal simply does not have -> say so honestly.
    if want and available and want not in available:
        return (f"The portal has no attendance data for {want}. "
                f"Available semesters: {', '.join(available)}.")

    lines = []
    for tr in soup.select("tr.att-subj-row"):
        tds = tr.find_all("td")
        if len(tds) < 5:
            continue
        lines.append(f"{tds[0].get_text(strip=True)}: {tds[2].get_text(strip=True)} hrs, "
                     f"{tds[3].get_text(strip=True)}, {tds[4].get_text(strip=True)}")

    if not lines:
        if available:
            return (f"No attendance rows for {want or 'the current semester'}. "
                    f"Available semesters: {', '.join(available)}.")
        return "No attendance recorded for this semester."
    return "\n".join(lines)


# ---------- subjects catalogue lookup ----------

@mcp.tool()
def get_subjects(
    subject_name: str | None = None,
    subject_code: str | None = None,
    year: int | None = None,
    semester: int | None = None,
    regulation: str | None = None
) -> list[dict]:
    """
    Look up subjects from the CSE curriculum catalogue using optional filters.

    Filters (all optional, combined with AND):
    - subject_name: official name or an alias (e.g. "DBMS", "Operating System")
    - subject_code: exact code (e.g. "CS2101") - use this to turn a code into a name
    - year: stage year number (1..4)
    - semester: semester number (1 or 2)
    - regulation: curriculum regulation (e.g. "R22", "PUC")

    If no filters are given, returns the whole catalogue.

    Each result includes a "term" (e.g. "e2_s1") that can be passed directly
    to get_marks / get_mt_marks.
    """
    results = []

    for term_key, semester_subjects in SUBJECTS.items():
        for subject in semester_subjects:

            if subject_name:
                searchable_names = [subject["subject_name"], *subject["aliases"]]
                if not any(subject_name.casefold() in name.casefold()
                           for name in searchable_names):
                    continue

            if subject_code and subject["subject_code"].casefold() != subject_code.casefold():
                continue

            if year is not None and subject["year"] != year:
                continue

            if semester is not None and subject["semester"] != semester:
                continue

            if regulation is not None and subject["regulation"].casefold() != regulation.casefold():
                continue

            results.append({**subject, "term": term_key.lower()})

    if not results:
        return [{"note": "No matching subjects found. "
                         "Try a different name, code, year or semester."}]
    return results


# ---------- exam results (grades + CGPA) ----------

@mcp.tool()
def get_marks(term: str | None = None, year: str | None = None, semester: int | None = None) -> dict:
    """Get exam results (grades + CGPA) for one semester.

    term: stage-semester code like 'e2_s1' or 'p1_s2' (preferred - comes from
          get_subjects' 'term' field).
    Or pass year ('e2', 'p1', ...) + semester (1 or 2).
    """
    if term:
        sem_code = term.lower().replace(" ", "")
    elif year and semester:
        sem_code = f"{year.lower().replace(' ', '')}_s{semester}"
    else:
        return {"error": "Provide term (e.g. 'e2_s1') or year+semester."}

    url = f"https://hub.rgukt.ac.in/hub/results/myresult?semester={sem_code}"
    cookie = get_cookie()
    r = requests.get(url, headers={"Cookie": cookie, "User-Agent": "Mozilla/5.0"}, timeout=20)
    if "Sign In" in r.text[:3000] or r.status_code in (401, 403):
        return {"error": "Session expired - please reconnect (log in to the Hub again)."}
    soup = BeautifulSoup(r.text, "html.parser")
    subject_marks = []

    # Select the subject grades table
    table = soup.select_one("table.table.table-sm.table-hover")
    if table is None:
        return {"error": "Marks table not found. Check your session or semester."}
    for tr in table.select("tbody tr"):
        td = tr.find_all("td")
        if len(td) != 6:
            continue
        subject_marks.append({
            "subject_code": td[0].get_text(strip=True),
            "subject_name": td[1].get_text(strip=True),
            "credits": td[2].get_text(strip=True),
            "grade": td[3].get_text(strip=True),
            "points": td[4].get_text(strip=True),
            "mode": td[5].get_text(strip=True),
        })

    # Extract CGPA
    cgpa_element = soup.select_one("span.badge.bg-success")
    cgpa = cgpa_element.get_text(strip=True) if cgpa_element else None

    if not subject_marks:
        return {"term": sem_code, "cgpa": cgpa,
                "message": "No subject marks found for this semester."}

    return {"term": sem_code, "cgpa": cgpa, "subject_marks": subject_marks}


# ---------- monthly / mid-term test (MT) marks ----------

@mcp.tool()
def get_mt_marks(stage: str | None = None, semester: int | None = None,
                 exam: str = "mt1", selected_mt: str | None = None) -> dict:
    """Monthly / mid test (MT) and related marks.

    Easiest: pass stage ('e4','e2','p1'...), semester (1 or 2), and exam:
      - 'mt1', 'mt2', 'mt3'  (mid tests)
      - 'AM' (assignment marks), 'LM' (lab marks)
      - 'cat1'..'cat5'       (year-wide; semester ignored)
    Or pass selected_mt directly (an exact option value), or nothing to list options.

    Returns subject_code, subject_name, classroom, marks, status per subject.
    """
    if not selected_mt and stage:
        start, err = resolve_stage(stage)
        if err:
            return {"error": err}
        ay = _ay_compact(start)
        e = exam.lower()
        if e.startswith("cat"):
            selected_mt = f"{e}ay{ay}"                        # cat3ay2425
        elif e in ("am", "lm"):
            selected_mt = f"{e.upper()}_sem{semester}ay{ay}"  # AM_sem1ay2425
        else:
            selected_mt = f"{e}sem{semester}ay{ay}"           # mt1sem1ay2425

    soup, err = _fetch("/hub/mt/mtresults", {"selected_mt": selected_mt} if selected_mt else None)
    if err:
        return {"error": err}

    options = [o.get("value") for o in soup.select("select[name=selected_mt] option") if o.get("value")]
    if not selected_mt:
        return {"available_mt": options,
                "note": "Pass stage + semester + exam, or one of these selected_mt values."}

    table = soup.select_one("table.datatable") or soup.select_one(".app-content table")
    marks = []
    if table:
        for tr in table.select("tbody tr"):
            td = tr.find_all("td")
            if len(td) >= 4:
                code = td[0].get_text(strip=True)
                marks.append({
                    "subject_code": code,
                    "subject_name": _name_for(code),   # code -> official name
                    "classroom": td[1].get_text(strip=True),
                    "marks": td[2].get_text(strip=True),
                    "status": td[3].get_text(strip=True),
                })

    if not marks:
        return {"selected_mt": selected_mt,
                "message": "No marks found for this test yet.",
                "available_mt": options}

    return {"selected_mt": selected_mt, "marks": marks}


# ---------- exam hall (not finalized yet) ----------

# @mcp.tool()
# def get_exam_hall() -> dict:
#     """Find the student's exam hall / seating allocation for upcoming exams."""
#     soup, err = _fetch("/hub/examhall/index")
#     if err:
#         return {"error": err}
#     tables = _tables(soup)
#     return {"halls": tables} if tables else {"message": "No exam hall allocation found right now."}


# ---------- academic profile ----------

@mcp.tool()
def get_academic_details():
    """Get academic details like name, branch, year, semester, ID, classroom and
    the current portal academic year."""

    cookie = get_cookie()
    url = "https://hub.rgukt.ac.in/hub/student/index"
    r = requests.get(url, headers={"Cookie": cookie, "User-Agent": "Mozilla/5.0"}, timeout=20)

    if "Sign In" in r.text or r.status_code in (401, 403):
        return {"error": "Cookie expired. Please login again."}

    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")

    details = {}

    # Student name
    name = soup.select_one("h4.mb-2.fw-bold")
    details["name"] = name.get_text(strip=True) if name else None

    # All four student information spans
    spans = soup.select("span.hub-hero-chip")
    values = [span.get_text(strip=True) for span in spans]

    details["id"] = values[0] if len(values) > 0 else None
    details["branch"] = values[1] if len(values) > 1 else None

    year_sem = values[2] if len(values) > 2 else None
    if year_sem:
        year, semester = year_sem.split("_")
        details["year"] = year
        details["semester"] = semester

    details["class"] = values[3] if len(values) > 3 else None

    # Current portal academic year (e.g. 2026 for ay2026-27), read from the page
    m = re.search(r"ay(20\d\d)-\d\d", r.text)
    details["academic_year_start"] = int(m.group(1)) if m else None

    return details


# ---------- outpass ----------

@mcp.tool()
def get_outpass_options() -> dict:
    """List the valid outpass 'purpose' (reason) values and the fields apply_outpass needs.
    Call this before applying so the reason is a valid option."""
    soup, err = _fetch("/hub/outpass/apply")
    if err:
        return {"error": err}
    purposes = [o.get("value") for o in soup.select('select[name="purpose"] option') if o.get("value")]
    return {
        "reasons": purposes,
        "required": ["purpose", "start_date (YYYY-MM-DDTHH:MM)", "end_date (YYYY-MM-DDTHH:MM)"],
        "note": "Destination defaults to your residential address unless you pass one.",
    }


@mcp.tool()
def apply_outpass(
    purpose: str,
    start_date: str,
    end_date: str,
    same_as_residential: bool = True,
    house_no: str | None = None,
    street: str | None = None,
    state: str | None = None,
    district: str | None = None,
    mandal: str | None = None,
    pincode: str | None = None,
) -> dict:
    """SUBMIT a real outpass application, but only after all rules pass.

    Confirm with the student before calling this.
    purpose: one of the reasons from get_outpass_options().
    start_date / end_date: 'YYYY-MM-DDTHH:MM' (e.g. '2026-12-22T09:00').
    same_as_residential: True uses the student's saved home address.

    Checks before submitting (returns the problems and does NOT submit if any fail):
    - departure at least 48 hours from now
    - departure time between 07:00 and 18:00
    - arrival after departure
    - current-semester overall attendance >= 70%
    - valid purpose and complete destination address
    - no existing pending outpass
    """
    problems = []

    # --- date/time rules ---
    try:
        start = datetime.fromisoformat(start_date)
        end = datetime.fromisoformat(end_date)
    except ValueError:
        return {"applied": False, "problems":
                ["start_date/end_date must be 'YYYY-MM-DDTHH:MM', e.g. 2026-12-22T09:00."]}

    now = datetime.now()
    if start < now + timedelta(hours=48):
        problems.append("Rule 1: departure must be at least 48 hours from now.")
    if not (time(7, 0) <= start.time() <= time(18, 0)):
        problems.append("Rule 2: departure (From) time must be between 7:00 AM and 6:00 PM.")
    if end <= start:
        problems.append("Rule 2: arrival (To) time must be after the departure time.")

    # --- attendance rule ---
    pct, err = _overall_attendance_percent()
    if err:
        problems.append(f"Could not verify attendance: {err}")
    elif pct is not None and pct < 70:
        problems.append(f"Rule 3: current-semester attendance is {pct}% (need >= 70%).")

    # --- purpose + address ---
    cookie = get_cookie()
    headers = {"Cookie": cookie, "User-Agent": "Mozilla/5.0"}
    r = requests.get("https://hub.rgukt.ac.in/hub/outpass/apply", headers=headers, timeout=20)
    if "Sign In" in r.text[:3000] or r.status_code in (401, 403):
        return {"applied": False, "problems": ["Session expired - reconnect (log in to the Hub again)."]}
    soup = BeautifulSoup(r.text, "html.parser")

    valid_purposes = [o.get("value") for o in soup.select('select[name="purpose"] option') if o.get("value")]
    if purpose not in valid_purposes:
        problems.append(f"Rule 4: '{purpose}' is not a valid reason. "
                        f"Use get_outpass_options() to see the allowed list.")

    addr = {"house_no": house_no, "street": street, "state": state,
            "district": district, "mandal": mandal, "pincode": pincode}
    if not same_as_residential:
        missing = [k for k, v in addr.items() if not v]
        if missing:
            problems.append(f"Rule 4: destination address incomplete ({', '.join(missing)}), "
                            f"or set same_as_residential=True.")

    # --- one pending request only ---
    pending, err = _has_pending_outpass()
    if err:
        problems.append(f"Could not check existing outpasses: {err}")
    elif pending:
        problems.append("Rule 6: you already have a pending outpass. "
                        "Check in on it before applying again.")

    # --- stop here if anything failed ---
    if problems:
        return {"applied": False, "problems": problems,
                "note": "Fix these and try again - nothing was submitted."}

    # --- all good: submit ---
    token = soup.select_one('input[name="_csrf"]')
    if token is None:
        return {"applied": False, "problems": ["Could not read _csrf token from the apply page."]}

    data = {
        "_csrf": token["value"],
        "purpose": purpose,
        "start_date": start_date,
        "end_date": end_date,
        "declaration": "on",
    }
    if same_as_residential:
        data["dest_same_as_residential"] = "on"
    else:
        data.update({
            "dest_house_no": house_no or "", "dest_street": street or "",
            "dest_state": state or "", "dest_district": district or "",
            "dest_mandal": mandal or "", "dest_pincode": pincode or "",
        })

    p = requests.post("https://hub.rgukt.ac.in/hub/outpass/apply",
                      data=data, headers=headers, timeout=20, allow_redirects=True)
    if "Sign In" in p.text[:3000] or p.status_code in (401, 403):
        return {"applied": False, "problems": ["Session expired during submit - reconnect and retry."]}

    ok = p.status_code in (200, 302) and "error" not in p.text.lower()[:3000]
    return {
        "applied": ok,
        "status_code": p.status_code,
        "message": "Outpass submitted - check 'My Outpasses' to confirm." if ok
                   else "Submission may have failed - check the portal.",
    }


if __name__ == "__main__":
    mcp.run(transport="stdio")