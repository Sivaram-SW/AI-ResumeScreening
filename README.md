# AI-Powered Resume Screening

This project extracts structured information from resumes and compares each candidate with a configured software engineer job description using Groq LLMs.

The project has two separate entry points:

- `resume_parser.py` is the backend and command-line batch parser.
- `app.py` is the separate Streamlit frontend that uses the parser functions.

## Requirements

- Python 3.13 or newer
- A valid Groq API key
- PDF or DOCX resume files

## Setup

1. Create and activate a virtual environment:

	```powershell
	python -m venv .venv
	.\.venv\Scripts\Activate.ps1
	```

2. Install dependencies:

	```powershell
	pip install -r requirements.txt
	```

3. Create a `.env` file in the project root:

	```text
	GROQ_API_KEY=your_groq_api_key
	```

	Keep the API key private and do not commit it to source control.

	The parser uses `openai/gpt-oss-20b` by default. To select another model available to your Groq account, add this optional setting:

	```text
	GROQ_MODEL=your_available_model_id
	```

## Add Resumes

Place candidate resumes in the `resumes/` directory. The parser supports:

- `.pdf`
- `.docx`

Other file types are skipped.

## Run

Run the backend parser from the project root:

```powershell
python resume_parser.py
```

For each resume, the script extracts candidate data, calculates a match score, and prints the two highest-scoring and two lowest-scoring candidates.

## Streamlit Frontend

Start the separate Streamlit frontend from the project root:

```powershell
python -m streamlit run app.py
```

Upload one or more PDF or DOCX resumes, select **Analyze resumes**, and review the ranked candidates and detailed match results in the browser.

## Notes

- The job description is currently defined directly in `resume_parser.py`.
- Each resume requires two Groq API calls: one for parsing and one for scoring.
- A valid `GROQ_API_KEY` is required before processing begins.
