"""
Generate classflow_demo.db — a fully-populated demo database for Tezaura.
Run:  python generate_demo_db.py
Output: classflow_demo.db  (copy this to replace classflow.db in the app data folder)
"""
import sqlite3, os, random
from datetime import date, timedelta

DB = "classflow_demo.db"
if os.path.exists(DB):
    os.remove(DB)

conn = sqlite3.connect(DB)
c = conn.cursor()

# ── SCHEMA ─────────────────────────────────────────────────────────────────
c.executescript("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    admission_number TEXT UNIQUE, name TEXT,
    class_standard TEXT, division TEXT DEFAULT '',
    gender TEXT DEFAULT 'Male', dob TEXT, address TEXT,
    school_name TEXT, father_name TEXT, father_occupation TEXT,
    father_phone TEXT, mother_name TEXT, mother_occupation TEXT,
    mother_phone TEXT, whatsapp_number TEXT,
    bus_stop TEXT, panchayat TEXT, remarks TEXT,
    photo_path TEXT, sslc_number TEXT DEFAULT NULL,
    admission_date TEXT, is_active INTEGER DEFAULT 1,
    activities TEXT DEFAULT NULL
);
CREATE TABLE IF NOT EXISTS fees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER, month_year TEXT, amount REAL, date_paid TEXT,
    FOREIGN KEY(student_id) REFERENCES students(id)
);
CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER, date TEXT, session TEXT DEFAULT 'Day', status TEXT,
    FOREIGN KEY(student_id) REFERENCES students(id)
);
CREATE TABLE IF NOT EXISTS exams (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT, class_standard TEXT, division TEXT DEFAULT '',
    subject TEXT, max_marks REAL, date TEXT
);
CREATE TABLE IF NOT EXISTS marks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    exam_id INTEGER, student_id INTEGER, marks_obtained REAL,
    FOREIGN KEY(exam_id) REFERENCES exams(id),
    FOREIGN KEY(student_id) REFERENCES students(id)
);
CREATE TABLE IF NOT EXISTS system_settings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    key TEXT UNIQUE, value TEXT
);
CREATE TABLE IF NOT EXISTS discontinued_students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    original_student_id INTEGER, admission_number TEXT,
    name TEXT, class_standard TEXT, division TEXT,
    date_left DATE, reason TEXT
);
CREATE TABLE IF NOT EXISTS alumni (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    admission_number TEXT UNIQUE, name TEXT, last_class TEXT,
    division TEXT, school_name TEXT, year_graduated TEXT,
    phone TEXT, address TEXT, photo_path TEXT, gender TEXT DEFAULT 'Male'
);
CREATE TABLE IF NOT EXISTS exam_subjects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    exam_id INTEGER NOT NULL, subject_name TEXT NOT NULL,
    max_marks REAL NOT NULL, sort_order INTEGER DEFAULT 0,
    FOREIGN KEY (exam_id) REFERENCES exams(id)
);
CREATE TABLE IF NOT EXISTS sslc_results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    admission_number TEXT UNIQUE,
    lang_i TEXT, lang_ii TEXT, english TEXT, hindi TEXT, maths TEXT,
    physics TEXT, chemistry TEXT, biology TEXT, social TEXT, it TEXT
);
CREATE TABLE IF NOT EXISTS library_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER, book_name TEXT, book_id TEXT,
    issue_date DATE, return_date DATE,
    FOREIGN KEY(student_id) REFERENCES students(id)
);
CREATE TABLE IF NOT EXISTS notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS fee_exemptions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL, month_year TEXT NOT NULL,
    reason TEXT DEFAULT '', created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(student_id, month_year),
    FOREIGN KEY(student_id) REFERENCES students(id)
);
""")

# ── SYSTEM SETTINGS ─────────────────────────────────────────────────────────
settings = [
    ("academic_year",     "2025-26"),
    ("setup_completed",   "1"),
    ("fee_class_8",       "550"),
    ("fee_class_9",       "550"),
    ("fee_class_10",      "600"),
    ("fee_class_8_old",   "500"),
    ("fee_class_9_old",   "500"),
    ("fee_class_10_old",  "550"),
    ("fee_class_8_from",  "July"),
    ("fee_class_9_from",  "July"),
    ("fee_class_10_from", "July"),
    ("centre_name",       "Vidyajyothi Tuition Centre"),
    ("centre_address",    "Near St. Mary's Church, Kunnuvazhy P.O., Pathanamthitta - 689 582"),
    ("centre_whatsapp",   "9447812345"),
]
c.executemany("INSERT OR REPLACE INTO system_settings (key, value) VALUES (?, ?)", settings)

# ── STUDENTS ─────────────────────────────────────────────────────────────────
kerala_schools = [
    "Govt. HSS Kunnuvazhy", "St. Joseph's HSS Pathanamthitta",
    "CBSE Model School Adoor", "Govt. Model HSS Thiruvalla",
    "Holy Family HSS Pandalam",
]
bus_stops = ["Kunnuvazhy Jn.", "Adoor Bus Stand", "Pandalam Market",
             "Konni Bridge", "Thiruvalla Town", "Ranni Junction"]
panchayats = ["Kunnuvazhy", "Ranni", "Pandalam", "Ezhamkulam",
              "Koipuram", "Naranganam"]
occupations = ["Farmer", "Teacher", "Business", "Driver", "Nurse",
               "Government Employee", "Carpenter", "Engineer"]
activities = ["Football", "Drawing", "Music", "Cricket",
              "Dance", "Reading", "Swimming", None]

# 30 students: 8 in class 8, 10 in class 9, 12 in class 10
student_data = [
    # (name, class, division, gender, dob, school_idx, bus_stop_idx)
    # Class 8
    ("Arjun Rajeev",       "8", "A", "Male",   "2012-06-15"),
    ("Ananya Suresh",      "8", "A", "Female", "2012-03-22"),
    ("Vishnu Krishnan",    "8", "B", "Male",   "2012-09-10"),
    ("Devika Mohan",       "8", "B", "Female", "2012-11-05"),
    ("Nithil Prakash",     "8", "A", "Male",   "2013-01-18"),
    ("Sreelakshmi Raju",   "8", "B", "Female", "2012-07-30"),
    ("Aadith Sajan",       "8", "A", "Male",   "2012-12-25"),
    ("Parvathy Nair",      "8", "B", "Female", "2012-05-08"),
    # Class 9
    ("Rohan Mathew",       "9", "A", "Male",   "2011-04-12"),
    ("Meera Thomas",       "9", "A", "Female", "2011-08-19"),
    ("Aryan Jose",         "9", "B", "Male",   "2011-06-03"),
    ("Alisha Samuel",      "9", "B", "Female", "2011-10-27"),
    ("Sreeraj Pillai",     "9", "A", "Male",   "2011-02-14"),
    ("Diya Babu",          "9", "B", "Female", "2011-09-01"),
    ("Akash Biju",         "9", "A", "Male",   "2011-07-22"),
    ("Gowri Menon",        "9", "B", "Female", "2011-03-30"),
    ("Harisankar Nair",    "9", "A", "Male",   "2011-05-17"),
    ("Nandana Rajan",      "9", "B", "Female", "2011-11-11"),
    # Class 10
    ("Abhishek Kumar",     "10", "A", "Male",   "2010-01-08"),
    ("Sreya Chandran",     "10", "A", "Female", "2010-04-25"),
    ("Midhun George",      "10", "B", "Male",   "2010-07-14"),
    ("Sneha Varghese",     "10", "B", "Female", "2010-09-03"),
    ("Rahul Sunil",        "10", "A", "Male",   "2010-03-19"),
    ("Aparna Deepak",      "10", "C", "Female", "2010-06-07"),
    ("Kevin Chacko",       "10", "C", "Male",   "2010-11-21"),
    ("Anjana Vijayan",     "10", "A", "Female", "2010-02-28"),
    ("Ashwin Jayakumar",   "10", "B", "Male",   "2010-08-16"),
    ("Lakshmi Pradeep",    "10", "C", "Female", "2010-12-09"),
    ("Jithin Rajan",       "10", "B", "Male",   "2010-05-31"),
    ("Naina Prakash",      "10", "C", "Female", "2010-10-04"),
]

father_first = ["Rajeev", "Suresh", "Krishnan", "Mohan", "Prakash", "Raju",
                "Sajan", "Nair", "Mathew", "Thomas", "Jose", "Samuel",
                "Pillai", "Babu", "Biju", "Menon", "Haridas", "Rajan",
                "Kumar", "Chandran", "George", "Varghese", "Sunil",
                "Deepak", "Chacko", "Vijayan", "Jayakumar", "Pradeep",
                "Rajan B", "Prakash N"]
mother_first = ["Sindhu", "Latha", "Suma", "Rekha", "Anitha", "Beena",
                "Sheeba", "Geetha", "Lissy", "Mariam", "Shiny", "Rani",
                "Suja", "Moly", "Bindu", "Vijaya", "Priya", "Sunitha",
                "Smitha", "Kavitha", "Rosy", "Aleyamma", "Shobha",
                "Deepa", "Soumya", "Preetha", "Liji", "Sreelatha",
                "Radha", "Asha"]

students_inserted = []
random.seed(42)
for i, (name, cls, div, gender, dob) in enumerate(student_data):
    adm = f"TZ{2024000 + i + 1}"
    sch = kerala_schools[i % len(kerala_schools)]
    bus = bus_stops[i % len(bus_stops)]
    panch = panchayats[i % len(panchayats)]
    f_name = father_first[i]
    m_name = mother_first[i]
    f_occ = occupations[i % len(occupations)]
    m_occ = occupations[(i + 3) % len(occupations)]
    phone_base = 9400000000 + i * 11111
    f_phone = str(phone_base)[:10]
    m_phone = str(phone_base + 1111)[:10]
    wa = f_phone
    addr_num = random.randint(10, 400)
    address = f"{addr_num}, {panch} Gramam, Pathanamthitta"
    adm_date = f"2024-0{(i%9)+1:01d}-{(i%28)+1:02d}"
    act = activities[i % len(activities)]
    sslc_no = f"SK{2025000 + i}" if cls == "10" else None
    remark = random.choice(["Good progress", "Needs improvement in Maths",
                            "Excellent student", "Very sincere",
                            "Active participant", None])
    c.execute("""INSERT INTO students
        (admission_number, name, class_standard, division, gender, dob, address,
         school_name, father_name, father_occupation, father_phone,
         mother_name, mother_occupation, mother_phone, whatsapp_number,
         bus_stop, panchayat, remarks, photo_path, sslc_number,
         admission_date, is_active, activities)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,1,?)""",
        (adm, name, cls, div, gender, dob, address, sch,
         f_name, f_occ, f_phone, m_name, m_occ, m_phone, wa,
         bus, panch, remark, None, sslc_no, adm_date, act))
    students_inserted.append((c.lastrowid, adm, name, cls, div, gender))

conn.commit()

# ── FEES ────────────────────────────────────────────────────────────────────
months_2025_26 = [
    ("April 2025", "2025-04-10"),
    ("May 2025",   "2025-05-08"),
    ("June 2025",  "2025-06-07"),
    ("July 2025",  "2025-07-05"),
    ("August 2025","2025-08-09"),
    ("September 2025","2025-09-06"),
    ("October 2025","2025-10-04"),
    ("November 2025","2025-11-08"),
    ("December 2025","2025-12-06"),
    ("January 2026","2026-01-10"),
    ("February 2026","2026-02-07"),
]
admission_fee = ("Admission Fee 2025", "2024-04-01", 500)

fee_map = {"8": 550, "9": 550, "10": 600}

for sid, adm, name, cls, div, gender in students_inserted:
    # Admission fee for everyone
    c.execute("INSERT INTO fees (student_id, month_year, amount, date_paid) VALUES (?,?,?,?)",
              (sid, admission_fee[0], admission_fee[2], admission_fee[1]))
    monthly = fee_map[cls]
    for j, (my, dpaid) in enumerate(months_2025_26):
        # ~85% pay; last 2 months some students skip (defaulters)
        if j >= 9 and sid % 5 == 0:  # a few defaulters for Jan-Feb
            continue
        if random.random() < 0.12:   # random ~12% skip any month
            continue
        c.execute("INSERT INTO fees (student_id, month_year, amount, date_paid) VALUES (?,?,?,?)",
                  (sid, my, monthly, dpaid))

conn.commit()

# ── FEE EXEMPTIONS ──────────────────────────────────────────────────────────
# Student id 3 (Vishnu) — exempt June due to financial hardship
# Student id 8 (Parvathy) — exempt April (joined late)
exemptions = [
    (3, "June 2025", "Financial hardship"),
    (8, "April 2025", "Joined after April"),
    (8, "May 2025",   "Joined after April"),
    (15, "August 2025", "Extended illness"),
]
for sid, my, reason in exemptions:
    c.execute("INSERT OR IGNORE INTO fee_exemptions (student_id, month_year, reason) VALUES (?,?,?)",
              (sid, my, reason))
conn.commit()

# ── ATTENDANCE ───────────────────────────────────────────────────────────────
# Generate attendance for Apr–Nov 2025 (Mon–Sat, skip Sundays)
def date_range(start, end):
    cur = start
    while cur <= end:
        yield cur
        cur += timedelta(days=1)

attend_start = date(2025, 4, 7)
attend_end   = date(2026, 1, 31)

for sid, adm, name, cls, div, gender in students_inserted:
    for d in date_range(attend_start, attend_end):
        if d.weekday() == 6:  # skip Sundays
            continue
        r = random.random()
        if r < 0.88:
            status = "Present"
        elif r < 0.94:
            status = "Absent"
        else:
            status = "Holiday"
        c.execute("INSERT INTO attendance (student_id, date, session, status) VALUES (?,?,?,?)",
                  (sid, d.isoformat(), "Day", status))

conn.commit()

# ── EXAMS & SUBJECTS & MARKS ─────────────────────────────────────────────────
exams_def = [
    # (name, class_list, divisions, date)
    ("First Term Exam", ["8","9","10"], {"8":["A","B"],"9":["A","B"],"10":["A","B","C"]}, "2025-09-15"),
    ("Second Term Exam",["8","9","10"], {"8":["A","B"],"9":["A","B"],"10":["A","B","C"]}, "2025-12-10"),
    ("Revision Test 1", ["10"],         {"10":["A","B","C"]},                              "2026-01-20"),
]

subjects_by_class = {
    "8":  [("Malayalam", 80), ("English", 80), ("Hindi", 40), ("Maths", 80), ("Science", 80), ("Social Science", 80)],
    "9":  [("Malayalam", 80), ("English", 80), ("Hindi", 40), ("Maths", 80), ("Physics", 40), ("Chemistry", 40), ("Biology", 40), ("Social Science", 80)],
    "10": [("Malayalam", 80), ("English", 80), ("Hindi", 40), ("Maths", 80), ("Physics", 40), ("Chemistry", 40), ("Biology", 40), ("Social Science", 80), ("IT", 40)],
}

exam_records = []  # (exam_id, class, division)

for exam_name, class_list, div_map, exam_date in exams_def:
    for cls in class_list:
        for div in div_map.get(cls, [""]):
            subjects = subjects_by_class[cls]
            # Insert exam header (uses first subject as legacy, real data in exam_subjects)
            c.execute("INSERT INTO exams (name, class_standard, division, subject, max_marks, date) VALUES (?,?,?,?,?,?)",
                      (exam_name, cls, div, subjects[0][0], subjects[0][1], exam_date))
            exam_id = c.lastrowid
            exam_records.append((exam_id, cls, div, exam_name))
            # exam_subjects
            for order, (subj, maxm) in enumerate(subjects):
                c.execute("INSERT INTO exam_subjects (exam_id, subject_name, max_marks, sort_order) VALUES (?,?,?,?)",
                          (exam_id, subj, maxm, order))
            # marks for each student in this class+div
            for sid, adm, name, scls, sdiv, gender in students_inserted:
                if scls == cls and sdiv == div:
                    for subj, maxm in subjects:
                        # Realistic marks distribution
                        pct = random.gauss(0.72, 0.14)
                        pct = max(0.3, min(1.0, pct))
                        obtained = round(maxm * pct)
                        c.execute("INSERT INTO marks (exam_id, student_id, marks_obtained) VALUES (?,?,?)",
                                  (exam_id, sid, obtained))

conn.commit()

# ── LIBRARY RECORDS ──────────────────────────────────────────────────────────
books = [
    ("Wings of Fire",        "LIB001"),
    ("The Alchemist",        "LIB002"),
    ("Goosebumps #1",        "LIB003"),
    ("Harry Potter - PS",    "LIB004"),
    ("Maths Olympiad Guide", "LIB005"),
    ("Science Wonders",      "LIB006"),
    ("English Grammar",      "LIB007"),
    ("Diary of a Wimpy Kid", "LIB008"),
]
issue_dates = ["2025-06-02","2025-07-10","2025-08-05","2025-09-12",
               "2025-10-03","2025-11-08","2025-12-01","2026-01-07"]
for i, (sid, adm, name, cls, div, gender) in enumerate(students_inserted[:20]):
    book, bid = books[i % len(books)]
    idate = issue_dates[i % len(issue_dates)]
    rdate = None if i % 4 == 0 else str((date.fromisoformat(idate) + timedelta(days=14)).isoformat())
    c.execute("INSERT INTO library_records (student_id, book_name, book_id, issue_date, return_date) VALUES (?,?,?,?,?)",
              (sid, book, bid, idate, rdate))
conn.commit()

# ── NOTES ────────────────────────────────────────────────────────────────────
notes = [
    ("Rohan Mathew (TZ2024009) will be absent on 2026-02-03 — informed by parent.", "2026-01-30 09:15:00"),
    ("Fee collection drive this Saturday. Remind all Class 10 students.", "2026-01-28 14:30:00"),
    ("First Term Exam result analysis meeting — Sunday 10 AM.", "2025-10-01 11:00:00"),
    ("Collect SSLC application forms from Class 10C students by Friday.", "2026-01-20 10:00:00"),
    ("Sneha Varghese needs extra attention in Maths — speak to parents.", "2026-01-15 16:45:00"),
]
for content, created_at in notes:
    c.execute("INSERT INTO notes (content, created_at) VALUES (?,?)", (content, created_at))
conn.commit()

# ── DISCONTINUED STUDENTS ─────────────────────────────────────────────────────
c.execute("""INSERT INTO discontinued_students
    (original_student_id, admission_number, name, class_standard, division, date_left, reason)
    VALUES (?, ?, ?, ?, ?, ?, ?)""",
    (None, "TZ2023101", "Akshay Sreekumar", "9", "A", "2025-05-20", "Relocated to Bangalore"))
c.execute("""INSERT INTO discontinued_students
    (original_student_id, admission_number, name, class_standard, division, date_left, reason)
    VALUES (?, ?, ?, ?, ?, ?, ?)""",
    (None, "TZ2023085", "Priya Menon", "8", "B", "2025-07-15", "Family reasons"))
conn.commit()

# ── ALUMNI ───────────────────────────────────────────────────────────────────
alumni_data = [
    ("TZ2022001", "Arun Prakash",    "10", "A", "Govt. HSS Kunnuvazhy",       "2024", "9447100001", "Kunnuvazhy, Pathanamthitta", "Male"),
    ("TZ2022002", "Sneha Rajan",     "10", "B", "St. Joseph's HSS Pathanamthitta", "2024", "9447100002", "Pandalam, Pathanamthitta", "Female"),
    ("TZ2021055", "Vivek Anand",     "10", "A", "CBSE Model School Adoor",    "2023", "9447100003", "Adoor, Pathanamthitta", "Male"),
    ("TZ2021063", "Divya Krishnan",  "10", "C", "Holy Family HSS Pandalam",   "2023", "9447100004", "Konni, Pathanamthitta", "Female"),
]
for adm, name, lcls, div, sch, yr, phone, addr, gender in alumni_data:
    c.execute("""INSERT OR IGNORE INTO alumni
        (admission_number, name, last_class, division, school_name, year_graduated, phone, address, photo_path, gender)
        VALUES (?,?,?,?,?,?,?,?,NULL,?)""",
        (adm, name, lcls, div, sch, yr, phone, addr, gender))
conn.commit()

# ── SSLC RESULTS (for class 10 students) ─────────────────────────────────────
grade_pool = ["A+", "A+", "A+", "A", "A", "B+", "B+", "B", "C+"]
for sid, adm, name, cls, div, gender in students_inserted:
    if cls == "10":
        grades = [random.choice(grade_pool) for _ in range(10)]
        c.execute("""INSERT OR IGNORE INTO sslc_results
            (admission_number, lang_i, lang_ii, english, hindi, maths,
             physics, chemistry, biology, social, it)
            VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
            (adm, *grades))
conn.commit()
conn.close()

print(f"[OK] Demo database created: {DB}")
print(f"   Students  : {len(students_inserted)}")
print(f"   Classes   : 8A, 8B, 9A, 9B, 10A, 10B, 10C")
print()
print("Copy this file to %LOCALAPPDATA%\\Tezaura\\classflow.db (installed app)")
print("  OR to d:\\Coding\\classFlow\\classflow.db (dev server)")
