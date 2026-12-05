### -GenAI Content Transformation Platform-

A Streamlit application that transforms uploaded or pasted content into summaries, quizzes, study questions, structured reports, study notes and simplified explanations using Google Gemini.

### Features
- Upload PDF and TXT files or paste text
- Gemini-powered content transformations
- Specialized prompt routing for each output type
- Download results as TXT or DOCX
- SQLite transformation history
- Premium dark Streamlit interface


### Requirements-
- Python 3.10 or newer
- Google AI Studio API key
- Internet connection for Gemini API calls


### Windows setup (VS Code / PowerShell)

1. Extract the ZIP and open the project folder in VS Code.
2. Open the terminal in the project folder.
3. Create a virtual environment:

   ```powershell
   python -m venv .venv
   ```


4. Activate it:-

   ```powershell
   .\\.venv\\Scripts\\Activate.ps1
   ```

   If PowerShell blocks activation, run:
   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\\.venv\\Scripts\\Activate.ps1
   ```



5. Install packages:-

   ```powershell
   python -m pip install -r requirements.txt
   ```



6. Copy `.env.example` to `.env`.
7. Get an API key from https://aistudio.google.com/ and place it in `.env`:

   ```env
   GEMINI_API_KEY=your_actual_key
   GEMINI_MODEL=gemini-2.5-flash
   ```

   

8. Start the app:-

   ```powershell
   python -m streamlit run app.py
   ```

   

9. Open the local address printed in the terminal (normally http://localhost:8501).

### Project structure-

```text
GenAI-Content-Transformation-Platform/
├── app.py
├── agents/
│   ├── manager_agent.py
│   └── summary_agent.py
├── database/
│   └── db.py
├── utils/
│   ├── export.py
│   ├── file_reader.py
│   └── gemini_client.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```



### Notes and limitations-
- The first version supports text-based PDFs. Scanned PDFs need OCR, which is not included.
- Long documents are currently limited to the first 45,000 characters sent to the model.
- AI-generated content can contain errors. Review results before submitting or relying on them.
- Never commit your `.env` file or share your API key.
- Gemini API availability, model names, quotas and billing are controlled by Google and may change. If the configured model is unavailable for your account, choose a currently available Flash model in Google AI Studio and update `GEMINI_MODEL`.

## Architecture-
The manager agent routes the selected task to a specialized prompt builder. A shared Gemini client executes the request. SQLite stores completed outputs. This is a lightweight agent-style workflow, not an autonomous multi-agent.
