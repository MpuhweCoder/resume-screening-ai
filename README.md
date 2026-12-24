# Resume Screening AI

Resume Screening AI parses PDF and text resumes, extracts skills, education, and experience, then ranks candidates against a job description. It includes a Streamlit interface and a command-line workflow.

## Assignment requirements

- Accepts PDF, TXT, and Markdown resumes.
- Extracts raw PDF/text content, skill keywords, education, and experience sections.
- Preprocesses text with tokenization, scikit-learn stop-word removal, and a small rule-based lemmatizer.
- Matches skills against the editable taxonomy in [`data/skills.json`](data/skills.json).
- Computes TF-IDF cosine similarity and combines it with skill coverage for a transparent ranking.
- Shows rank, match details, and an individual summary for each candidate.
- Exports the ranking as CSV.

The score is `40% text similarity + 60% required/preferred skill coverage`. If the job description specifies a minimum number of years, a mild experience adjustment is applied. These scores are screening aids, not hiring decisions.

## Run the web app

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

The sample data-scientist job description is preloaded as an editable example. Upload actual PDF or text resumes to analyze them. Results remain in the current Streamlit session; the app does not persist candidate records.

## Run the command-line version

```powershell
python -m resume_screener.cli `
  --jd data\job_descriptions\data_scientist.txt `
  --resumes data\sample_resumes `
  --csv outputs\ranking.csv `
  --markdown outputs\report.md `
  --top 5
```

## Run tests

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest
```

## Project structure

```text
resume-screening-ai/
├── app.py                 # Streamlit interface
├── resume_screener/
│   ├── parser.py          # PDF and text extraction
│   ├── preprocess.py      # tokenization, stop words, lemmatization
│   ├── skills.py          # taxonomy matching and aliases
│   ├── sections.py        # name, education, experience extraction
│   ├── scoring.py         # TF-IDF, cosine similarity, skill coverage
│   ├── pipeline.py        # end-to-end screening and ranking
│   ├── report.py          # candidate summaries and CSV/Markdown output
│   └── cli.py             # command-line interface
├── data/                  # skill taxonomy, sample job and resumes
├── docs/SAMPLE_REPORT.md  # example report
├── outputs/               # sample CSV output
└── tests/
```

## Limitations

- Section and name extraction are heuristic; resume layouts and headings vary.
- The lemmatizer is rule-based, not a full linguistic model.
- Skills outside the configured taxonomy are not counted.
- Scanned image-only PDFs require OCR and are reported as unreadable when no text is extractable.
- The interface is a single-session screening tool; it does not include authentication, a database, interview management, or recruitment pipeline features.

The sample resumes are fictional. See [`LICENSE`](LICENSE) for licensing information.
