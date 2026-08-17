# Job & Internship Finder — Setup Guide (Hinglish)

Ye tool tumhara resume padhkar, uske hisaab se **RemoteOK** (remote/tech jobs)
aur **Adzuna India** (jobs + internships) se matching results dhundh kar
ek **Excel file** bana deta hai.

## 1. Ek baar ka setup

1. Is poore folder ko apne computer me kahi bhi rakh lo (e.g. Desktop pe).
2. Apna resume (PDF ya DOCX) isi folder me daalo aur naam rakho `resume.pdf`
   (agar `.docx` hai to `job_finder.py` file kholo aur upar `RESUME_PATH`
   line me `"resume.docx"` likh do).
3. Python install karo agar nahi hai: https://www.python.org/downloads/
   (install karte waqt "Add Python to PATH" zaroor tick karo — Windows par)
4. Terminal / Command Prompt me is folder me jaakar ye command chalao:
   ```
   pip install -r requirements.txt
   ```
5. **(Recommended, optional)** Adzuna se India jobs + internships ke liye
   FREE API key lo:
   - https://developer.adzuna.com/ par jaakar signup karo
   - "App ID" aur "App Key" milega
   - `job_finder.py` file kholo, upar CONFIG section me:
     ```python
   
     ```
   - Agar ye skip kiya to sirf RemoteOK (remote/tech) jobs milengi,
     India-specific jobs & internships nahi milengi.

## 2. Daily use (bas ye karna hai)

- **Windows:** `run.bat` par double-click karo
- **Mac / Linux:** terminal me `./run.sh` chalao (ya double-click, agar
  system allow kare)

Kuch second me ek Excel file `results/jobs_<aaj ki date>.xlsx` bankar
apne-aap khul jaayegi — usme sari matching jobs/internships,
company, location, matched skills aur link honge, sabse zyada
matching wale sabse upar.

## 3. Har roz naya resume update karna ho to?

Bas `resume.pdf` file replace kar do usi naam se — script khud naya
padh legi, kuch aur badalne ki zaroorat nahi.

## 4. Automatic daily run chahiye (optional, bina button daba ke)

- **Windows:** Task Scheduler me `run.bat` ko daily ek time pe run
  karne ke liye add kar sakte ho.
- **Mac/Linux:** `crontab -e` me ye line daalo (roz subah 9 baje ke liye):
  ```
  0 9 * * * /path/to/job_finder/run.sh
  ```

## Notes

- Skills list (`SKILLS_DB`) `job_finder.py` ke andar hai — agar koi apna
  specific skill missing lage to wahi list me add kar sakte ho.
- RemoteOK zyada tar **tech/remote** jobs deta hai. Non-tech roles
  (marketing, sales, HR, etc.) ke liye Adzuna zyada kaam aayega,
  isliye Adzuna key set karna recommended hai.
