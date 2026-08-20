# Project changes

This file records the important changes made during development of the AI-powered resume screening project.

## 1. Groq API key validation

**Where:** `resume_parser.py`

**What changed:**

- Added trimming of whitespace around `GROQ_API_KEY`.
- Replaced the generic API error with a clearer message when the key is missing.

**Why:** The first run failed with a Groq `401 Invalid API Key` error. The key was present, but the PowerShell session had an older environment variable that overrode the value loaded from `.env`.

**Result:** The difference between the `.env` key and the stale process-level key was identified. Clearing the session variable allowed the current `.env` key to be used.

## 2. Pydantic list defaults fixed

**Where:** `resume_parser.py`, `Resume` and `Experience` models

**What changed:** Mutable list defaults such as `[]` were replaced with `Field(default_factory=list)`.

**Why:** Each parsed model should receive its own independent list. Shared mutable defaults can cause data from one resume to leak into another model instance.

## 3. Groq model replacement

**Where:** `resume_parser.py`

**What changed:**

- The unavailable `llama-3.3-70b-versatile` model was replaced.
- The model became configurable through `GROQ_MODEL`.
- The default was set to `openai/gpt-oss-20b`.

**Why:** Groq returned a `404 model_not_found` error for the original Llama model. The available models were queried from the configured Groq account, and `openai/gpt-oss-20b` was selected because it was available and smaller than the 120B alternative.

## 4. JSON generation reliability

**Where:** All Groq chat completion calls in `resume_parser.py`

**What changed:** Added `max_completion_tokens = 4096` and passed it to the job extraction, resume parsing, and candidate scoring calls.

**Why:** One resume caused Groq to return a `400 json_validate_failed` error because the model reached the completion limit before producing valid JSON.

**Result:** The model receives enough output space to complete the nested resume schema and return valid structured JSON more reliably.

## 5. Per-resume failure handling

**Where:** `resume_parser.py`, the batch-processing loop

**What changed:** Resume reading, parsing, and scoring were wrapped in a `try/except` block.

**Why:** A single malformed document, unreadable file, API response problem, or validation error should not stop all remaining candidates from being processed.

**Result:** Failed candidates are reported with `Skipped: ...`, and processing continues with the next supported resume.

## 6. Parser made reusable and import-safe

**Where:** `resume_parser.py`

**What changed:**

- Added `extract_job()` for job-description extraction.
- Added `run_batch()` for the existing command-line workflow.
- Moved batch execution under `if __name__ == "__main__":`.
- Kept the existing CLI behavior of printing the top and lowest candidates.

**Why:** The Streamlit frontend needs to import parser functions without automatically running the entire batch or making API calls during import.

**Result:** `resume_parser.py` works both as a command-line script and as a reusable backend module.

## 7. Requirements file added and updated

**Where:** `requirements.txt`

**What changed:** Added the runtime dependencies:

- `groq`
- `pypdf`
- `python-docx`
- `python-dotenv`
- `streamlit`

**Why:** A `requirements.txt` file makes it easy to install the complete project environment with one command:

```powershell
pip install -r requirements.txt
```

## 8. README documentation added

**Where:** `README.md`

**What changed:** Documented:

- Project purpose
- Python and API-key requirements
- Virtual environment setup
- Dependency installation
- `.env` configuration
- Supported PDF and DOCX files
- CLI parser command
- Streamlit frontend command
- Configurable `GROQ_MODEL`
- The two API calls made for each resume

**Why:** The project initially had an empty README. The new documentation explains how to install, configure, run, and understand the application.

## 9. Separate Streamlit frontend created

**Where:** `app.py`

**What changed:** Created a separate Streamlit application that:

- Accepts multiple PDF and DOCX uploads.
- Saves uploaded files temporarily for the existing readers.
- Uses `resume_parser.py` to extract the job, parse resumes, and calculate scores.
- Shows processing progress.
- Skips failed uploads without stopping the rest.
- Displays ranked candidates.
- Shows top score and average score metrics.
- Displays candidate email and skills.
- Provides expandable JSON match details.
- Stores results in `st.session_state` during reruns.

**Why:** The project needed a simple browser-based frontend while keeping the parser backend separate.

## 10. Streamlit layout simplified

**Where:** `app.py`

**What changed:** The interface was reduced to a focused single-page flow:

1. Page title and short description.
2. Upload area.
3. Analyze button.
4. Result metrics.
5. Ranking table.
6. Expandable candidate details.

**Why:** The goal was to make the application easy to understand and keep the layout proportional across screen sizes.


## Current commands

Run the command-line batch parser:

```powershell
python resume_parser.py
```

Run the Streamlit frontend:

```powershell
python -m streamlit run app.py
```

The frontend and backend are separate files, but the frontend reuses the parsing and scoring functions from `resume_parser.py`.
