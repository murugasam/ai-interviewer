# Product Requirement Document (PRD): AI Interview Coach

**Version:** 1.0  
**Date:** December 20, 2026  
**Tech Stack:** Python, Streamlit, Groq API (LLM), Beyond Presence API (Video Avatar), PDF/DOCX Parsing  

---

## 1. Executive Summary
The **AI Interview Coach** is an interactive web application built in Python using Streamlit. It helps job seekers practice for interviews by uploading their resume, specifying a target role, and engaging in a realistic mock interview via either a **Text Chatbot** or an **Interactive Video Avatar**. At the end of the session, the AI evaluates the candidate's performance and provides a detailed score and actionable feedback.

### Core Objectives
* Provide a realistic, personalized mock interview experience based on the user's actual resume and target job role.
* Showcase practical integration of modern AI engineering skills: **Python, LLMs, Chatbot Design, Streamlit UI, and REST APIs**.
* Maintain a low-cost/free-tier architecture by leveraging **Groq** for ultra-fast LLM inference and **Beyond Presence** for lifelike video avatar interactions.

---

## 2. Target Audience
* **Job Seekers & Students:** Looking to practice technical and behavioral interviews tailored to their specific resumes.
* **Career Switchers:** Wanting to test how their existing experience aligns with a new target role.

---

## 3. User Flow
1. **Onboarding:** User enters their **Name**.
2. **Role Definition:** User enters the **Role** they are applying for (e.g., *Python Backend Developer*, *Data Analyst*).
3. **Resume Upload:** User uploads their resume in **PDF** or **DOCX** format.
4. **Resume Parsing & Analysis:** The system extracts text from the uploaded file, sends it to the **Groq LLM**, and builds a structured candidate profile (skills, experience, projects) to tailor the interview questions.
5. **Mode Selection:** User chooses between:
   * **Text Interview:** A classic conversational chatbot interface inside Streamlit.
   * **Video Interview:** An interactive session powered by a **Beyond Presence** AI Video Avatar.
6. **Interview Execution:** The AI asks 5–7 role-specific and resume-based questions one by one, adapting follow-up questions based on the user's answers.
7. **Evaluation & Scoring:** Once the interview concludes, the AI generates a comprehensive evaluation report including an overall score (out of 100), category breakdowns, strengths, and areas for improvement.

---

## 4. Functional Requirements

### 4.1 User Input & Setup
* **FR-1.1:** Input field for Candidate Name (required).
* **FR-1.2:** Input field for Target Job Role (required).
* **FR-1.3:** File uploader accepting `.pdf` and `.docx` files only, with a size limit of 5 MB.

### 4.2 Resume Parsing Engine
* **FR-2.1:** Extract raw text from PDF files (using `pypdf` or `pdfplumber`) and DOCX files (using `python-docx`).
* **FR-2.2:** Clean and truncate/summarize extracted text to fit comfortably within the LLM context window.
* **FR-2.3:** Store extracted resume context in `st.session_state` for use throughout the interview.

### 4.3 Mode 1: Text Interview (Chatbot)
* **FR-3.1:** Utilize Streamlit's native chat elements (`st.chat_message`, `st.chat_input`).
* **FR-3.2:** Maintain full conversation history in `st.session_state.messages`.
* **FR-3.3:** Stream or display AI responses generated via the **Groq API** (e.g., using `llama-3.3-70b-versatile` or `llama-3.1-8b-instant`).
* **FR-3.4:** Automatically detect when the configured number of questions is reached (or provide an "End Interview" button).

### 4.4 Mode 2: Video Interview (Beyond Presence Avatar)
* **FR-4.1:** Integrate with the **Beyond Presence API** to initialize an avatar session/agent.
* **FR-4.2:** Pass the dynamic system prompt (including candidate name, target role, and resume summary) to the Beyond Presence agent so the video avatar asks personalized questions.
* **FR-4.3:** Embed the live video avatar stream/iframe cleanly inside the Streamlit interface.
* **FR-4.4:** Capture the session transcript at the end of the video call to pass back to Groq for unified scoring.

### 4.5 Scoring & Feedback Module
* **FR-5.1:** Send the complete interview transcript, target role, and resume summary to the Groq LLM using **Structured JSON Output**.
* **FR-5.2:** Generate a scorecard containing:
  * **Overall Score** ($0 - 100$)
  * **Technical / Role Fit Score** ($0 - 10$)
  * **Communication & Clarity Score** ($0 - 10$)
  * **Resume Alignment Score** ($0 - 10$)
  * **Key Strengths** (bulleted list)
  * **Areas for Improvement** (bulleted list)
  * **Sample Better Answer** for the weakest response.
* **FR-5.3:** Render the final scorecard visually in Streamlit using metrics (`st.metric`), progress bars (`st.progress`), and expandable sections.

---

## 5. Non-Functional Requirements
* **Performance:** Groq API inference should return text responses in under 2 seconds.
* **Usability:** Clean, step-by-step UI using Streamlit sidebar or multi-stage session state (`setup` $\rightarrow$ `interview` $\rightarrow$ `report`).
* **Security & Privacy:** 
  * Store API keys securely using `.env` (`python-dotenv`) or `st.secrets`.
  * Do not permanently store uploaded resumes on disk; process them in memory (`BytesIO`).
* **Error Handling:** Gracefully handle corrupted files, empty resumes, network timeouts, or API rate limits with user-friendly `st.error()` messages.

---

## 6. Technical Architecture & Skills Mapping

| Skill Area | Implementation in Project |
| :--- | :--- |
| **Python** | Core application logic, file parsing (`BytesIO`), state management, JSON handling. |
| **Streamlit** | Frontend UI, chat components, file uploader, embedded video iframe, metric dashboards. |
| **LLM** | Groq API integration, prompt engineering (System Prompt, Interviewer Persona, Rubric Evaluator). |
| **Chatbot** | Multi-turn conversation memory, dynamic follow-up questioning, turn tracking. |
| **API** | REST API integration with **Groq** and **Beyond Presence**, authentication via API keys, error handling. |

### Recommended Python Libraries (`requirements.txt`)
```text
streamlit
groq
python-dotenv
pypdf
python-docx
requests
pydantic
```

---

## 7. Prompt Engineering Strategy

### 7.1 Interviewer System Prompt (Text & Video)
> *"You are an experienced, friendly, and professional Hiring Manager conducting a mock interview for the role of `{role}`. The candidate's name is `{name}`. Below is a summary of their resume: `{resume_summary}`. Ask one question at a time. Start with a brief greeting and an opening question. Base your questions on both the target role and specific projects/skills mentioned in their resume. After `{max_questions}` questions, thank the candidate and conclude the interview."*

### 7.2 Evaluator System Prompt (Scoring)
> *"You are an expert career coach and technical recruiter. Evaluate the following interview transcript for the `{role}` position against the candidate's resume. Return a strict JSON object with keys: `overall_score` (0-100), `technical_score` (0-10), `communication_score` (0-10), `resume_alignment_score` (0-10), `strengths` (list of strings), `improvements` (list of strings), and `feedback_summary` (string)."*

---

## 8. Suggested Project Folder Structure
```text
ai-interview-app/
├── app.py                  # Main Streamlit application & UI flow
├── utils/
│   ├── __init__.py
│   ├── resume_parser.py    # PDF/DOCX text extraction logic
│   ├── llm_service.py      # Groq API wrapper (chat + scoring)
│   └── avatar_service.py   # Beyond Presence API integration
├── .env                    # API keys (GROQ_API_KEY, BEYOND_PRESENCE_API_KEY)
├── .gitignore              # Ignore .env and __pycache__
├── requirements.txt        # Python dependencies
└── PRD.md                  # Product Requirement Document
```

---

## 9. Development Roadmap & Milestones

* **Phase 1: Core Setup & Parsing (Day 1)**
  * Initialize Streamlit app, collect Name/Role/Resume, and implement PDF/DOCX text extraction.
* **Phase 2: Text Interview Chatbot (Day 2)**
  * Connect Groq API, implement multi-turn chat interface with interviewer persona and question counter.
* **Phase 3: Evaluation & Scorecard (Day 3)**
  * Build the JSON scoring prompt and design the results dashboard in Streamlit.
* **Phase 4: Video Avatar Integration (Day 4–5)**
  * Connect Beyond Presence API, pass dynamic interview context to the avatar, embed the video stream, and hook up transcript scoring.
* **Phase 5: Polish & Deployment (Day 6)**
  * Add error handling, refine UI styling, test edge cases, and deploy to **Streamlit Community Cloud**.

---

## 10. Risks & Mitigations
* **Risk:** Beyond Presence API free-tier limits or latency.  
  * *Mitigation:* Keep Text Interview mode as a fully functional default/fallback option.
* **Risk:** Resume is too long or formatted weirdly (e.g., scanned image PDFs).  
  * *Mitigation:* Add a warning when extracted text is empty or shorter than 50 characters, advising the user to upload a text-based PDF/DOCX.
* **Risk:** LLM returns invalid JSON during scoring.  
  * *Mitigation:* Enable Groq's JSON mode (`response_format={"type": "json_object"}`) and wrap parsing in a `try/except` block with a fallback retry.