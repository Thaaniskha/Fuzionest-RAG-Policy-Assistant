# RAG-Based HR Policy Assistant with Two-Agent Verification

This terminal chatbot answers questions using the U.S. Department of Labor's
Fact Sheet #28 about the Family and Medical Leave Act (FMLA). It retrieves
source passages from a local ChromaDB database, asks Gemini to draft a cited
answer, and uses a separate Gemini verification pass before returning the
answer.

The included PDF is a four-page printout of the publicly available DOL fact
sheet. It is a general federal FMLA summary, not an organization-specific HR
policy or legal advice.

## Architecture and workflow

1. `document_processor.py` extracts selectable text from each PDF page,
   identifies section headings, and splits the text into smaller chunks.
   Every chunk keeps its PDF page number and section.
2. `vector_store.py` embeds chunks with `all-MiniLM-L6-v2` and stores them in
   a persistent local ChromaDB collection.
3. Agent 1 in `agents.py` retrieves the three nearest chunks and drafts an
   answer using only those passages. Policy statements include `[Page N]`
   citations.
4. Agent 2 in `agents.py` checks the claims and citations against the same
   passages. If it rejects the answer, Agent 1 can revise it up to two times.
   The assistant reports that an answer could not be verified if all attempts
   fail.
5. `main.py` displays the question, retrieved passages, initial answer,
   verification feedback, any revisions, and the final answer. It keeps
   accepting questions until you type `exit` or `quit`.

The verifier is an LLM-based check with fail-closed validation for malformed
verifier output and citations to pages that were not retrieved. As with any
LLM-based system, it should not be treated as a legal authority or a guarantee
of correctness.

## Technologies

- Python
- ChromaDB
- `sentence-transformers` with `all-MiniLM-L6-v2`
- PyPDF (`pypdf`)
- Gemini API via `google-genai`
- `python-dotenv`

## Installation

Open PowerShell in this project folder and create a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

The first run downloads the sentence-transformer model, which may take a few
minutes and requires internet access.

## Configure the Gemini API key

Copy the example environment file and add your Gemini API key:

```powershell
Copy-Item .env.example .env
```

Edit `.env` and replace `your_api_key_here` with your key. The `.env` file is
ignored by Git and should not be shared or committed.

## Run

```powershell
python main.py
```

The first startup extracts and indexes the included PDF into the local
`chroma_db` folder. Later starts rebuild the indexed chunks from the bundled
PDF so its content and page metadata stay in sync.

## Example questions

1. What are the eligibility requirements for FMLA leave?
2. How much military caregiver leave may an eligible employee take?
3. How many annual vacation days does Acme provide? (The document does not
   specify Acme's company-specific vacation entitlement.)

## Project files

```text
.
├── .env.example
├── .gitignore
├── README.md
├── agents.py
├── data/
│   └── US_DOL_FMLA_Fact_Sheet.pdf
├── document_processor.py
├── main.py
├── requirements.txt
└── vector_store.py
```

## Source document

- [U.S. Department of Labor: Fact Sheet #28, The Family and Medical Leave
  Act](https://www.dol.gov/agencies/whd/fact-sheets/28-fmla)

The DOL serves this fact sheet as a public webpage. The bundled four-page PDF
is a printout of that page; all citations use its physical PDF page numbers.
