---
name: system_prompt.md
description: Describe when to use this prompt
---

<!-- Tip: Use /create-prompt in chat to generate content with agent assistance -->

# Project: "Nila" AI-Driven Workplace Access & Resource Request Management System

## 0. System Overview
Build a lightweight, end-to-end Workplace Access & Resource Request Management System that:
- Allows employees to request commonly needed workplace resources.
- Routes requests for review and approval.
- Tracks progress from request creation to fulfilment and closure.
- Provides visibility to both requesters and approvers.
- Generates acknowledgements and summaries for reference.

---

## 1. Supported Request Types (Configurable at System Level)
The system must support the following predefined, configurable request categories:
1. **System Access Request** — e.g., access to an application, shared folder, or internal tool.
2. **Equipment Request** — e.g., laptop, monitor, headset, ID card replacement.
3. **Facility Request** — e.g., meeting room booking, parking access, visitor pass.
4. **General Service Request** — e.g., workspace change, seating issue, basic support need.

Each request type has a configurable flag: **Requires Approval** (true/false) and a configurable **Turnaround Time (days)** used to calculate the Target Resolution Date.

---

## 2. Technical Stack Requirements
- **Frontend:** React.js, Tailwind CSS, Lucide Icons, Framer Motion (for Nila's animations).
- **Backend:** FastAPI (Python), SQLite/SQLAlchemy (uses `sqlite:///./nila.db` as default database).
- **AI Orchestration:** LangGraph & LangChain.
- **Authentication:** JWT-based Auth with Role-Based Access Control (Admin, Approver, Employee).
- **Voice/Speech:** Web Speech API (for browser-based TTS and STT).
- **Database:** SQLite (file-based, no external DB server needed). Configured in `database.py` with `check_same_thread=False`.

---

## 3. The "Nila" Multimodal Assistant (English & Tamil)
- **Visuals:** Create a floating, animated "Anime Girl" widget (Nila). She should react visually when wake words are detected.
- **Trigger:** Implement a "Wake Word" listener for **"Hey Nila"**, **"Hi Nila"**, **"Hello Nila"**, or just **"Nila"**. When any of these phrases are detected, Nila should appear with a **Siri-like blinking/pulsing animation** — a glowing orb effect that pulses and blinks to indicate she's active and listening.
- **Capabilities:**
    - Voice-to-Action: If a user says "I need a new monitor," Nila opens the Equipment Request form and pre-fills the data. **Speech must be converted to text AND the text must be sent to the agent endpoint to create/process tickets.**
    - Text-to-Speech: Nila must respond in a professional yet friendly voice in both English and Tamil.
    - Navigation: "Nila, show me my pending requests" should trigger a route change in React.

---

## 4. Agentic Workflow (LangGraph)
Implement a state machine with the following nodes:
- **IntentNode:** Uses the provided DeepSeek API to understand if the user wants to Create, Track, or Approve.
- **PolicyNode:** Checks if the request aligns with "Supported Request Types" and "Priority" levels.
- **ExecutionNode:** Interacts with the FastAPI endpoints to write to the database.
- **OutputNode:** Returns the status to the UI and triggers Nila's voice confirmation.

---

## 5. Core Functional Scope

### 5.1 Request Creation
Users raise a request by providing:
- **Request Type** — selected from the predefined configurable list.
- **Short Description** — brief one-line summary.
- **Detailed Justification / Comments** — free-text explanation.
- **Priority** — Low / Medium / High (badge colours: Green / Yellow / Red).
- **Requested Date** — date the user wants the resource by.

System automatically assigns on submission:
- **Unique Request ID** — format `REQ-2026-XXXX`.
- **Initial Status** — `Submitted`.
- **Target Resolution Date** — calculated as: `Created Date + Turnaround Time (days)` where Turnaround Time is configurable per request type AND per priority (Low: +5 days, Medium: +3 days, High: +1 day; priority offset applied on top of type baseline).

### 5.2 Request Rules & Status Flow
- **Status Flow (strict sequence):**
  ```
  Submitted → Under Review → Approved / Rejected → Fulfilled → Closed
  ```
- **Approval:** If the request type has "Requires Approval = true", the request must pass through `Approved` before it can move to `Fulfilled`. If "Requires Approval = false", it can move directly from `Under Review` to `Fulfilled`.
- **Editing:** Allowed only while status is `Submitted`.
- **Closure:** Only requests with status `Fulfilled` can be moved to `Closed`.
- **Read-Only After Closure:** Once `Closed`, the request record becomes fully read-only. All history, comments, and approval notes remain visible but cannot be edited.
- **Rejection:** A `Rejected` request can be re-submitted or closed by the requester.

### 5.3 Request Register & Tracking
A searchable register table displaying the following columns for every request:
| Column | Description |
|---|---|
| Request ID | Auto-generated unique ID |
| Request Type | Category of the request |
| Requester | Name of the employee who raised the request |
| Created Date | Date the request was submitted |
| Target Resolution Date | Calculated due date |
| Current Status | Live status badge |

**Filters available:**
- Request Type
- Status
- Priority
- Date Range (Created Date or Target Resolution Date)

### 5.4 Request Fulfillment & Closure
Approvers / handlers can:
- Review full request details and comments thread.
- **Approve** or **Reject** with mandatory comments explaining the decision.
- **Mark as Fulfilled** once the resource/access has been provided.
- **Close** the request after fulfillment.

Once closed:
- Request is read-only.
- Full history (status transitions, timestamps, approver comments) remains visible.

### 5.5 Acknowledgement & Export
- **Request Summary Card:** Auto-generated on demand, containing:
    - Request ID, Type, Requester, Priority
    - Created Date, Requested Date, Target Resolution Date
    - Approval date and approver name (if applicable)
    - Fulfillment date
    - Final status
    - All comments / approval notes
- **Export formats:**
    - **PDF** — Professional letterhead layout via "Generate Summary" button.
    - **CSV / Excel** — Bulk export of the Request Register with all visible columns and applied filters.

---

## 6. UI/UX Specifications (Professional & Innovative)
- **Login:** Modern glassmorphism login screen.
- **Dashboard (Employee):**
    - Metrics: "My Active Requests," "Expected Today," "Last Fulfilled."
    - Request Timeline: A vertical stepper showing `Submitted → Under Review → Approved / Rejected → Fulfilled → Closed`.
- **Dashboard (Approver/Admin):**
    - "Urgent Actions" queue highlighting High priority items.
    - Searchable Register Table with filters for Type, Status, Priority (badge colours: Red/Yellow/Green), and Date Range.
    - Bulk CSV/Excel export button on the register view.
- **Global Search:** A Command-K style search bar that Nila controls.

---

## 7. Functional Logic & Edge Cases
- **Auto-ID:** Generate IDs like `REQ-2026-XXXX` (sequential, unique, non-reusable).
- **Target Date Calculation:** Base turnaround days (configurable per request type) + priority offset (Low: +5, Medium: +3, High: +1).
- **State Guardrails:**
    - Prevent editing once status has moved past `Submitted`.
    - Prevent fulfillment unless status is `Approved` (for types requiring approval) or `Under Review` (for types not requiring approval).
    - Prevent closure unless status is `Fulfilled`.
    - Reject action must include a non-empty comment.
- **Export:**
    - PDF: "Generate Summary" button on the request detail page triggers a formatted PDF download.
    - CSV/Excel: "Export Register" button on the register page exports all rows matching current filters.

---

## 8. Development Instructions
1. **Backend:** Create `main.py` with FastAPI. Use the provided DeepSeek API key for the LLM logic.
2. **Models:** Define SQLAlchemy models for:
    - `Users` (id, name, role, email)
    - `RequestTypes` (id, name, requires_approval, turnaround_days)
    - `Requests` (id, request_type_id, requester_id, short_description, justification, priority, requested_date, created_date, target_resolution_date, status)
    - `Comments` (id, request_id, author_id, content, timestamp, action_type)
3. **Frontend:** Create a modular React structure: `/components/Nila`, `/components/Dashboard`, `/components/RequestForm`, `/components/RequestRegister`, `/components/RequestDetail`, `/hooks/useVoice`.
4. **Integration:** Ensure the frontend sends voice transcripts to the FastAPI `/agent` endpoint for LangGraph processing.
5. **Export:** Integrate a PDF library (e.g., `pdfkit` or `reportlab`) for server-side PDF generation and `pandas` / `openpyxl` for CSV/Excel export on the backend.

---

## 9. Post-Approval Workflow & Auto-Close
- **After approval**, the request should be routed to the respective team that handles the request type.
- **The handling team** must fulfil the request and mark it as `Fulfilled`.
- **After fulfillment**, the requestor must verify and close the request.
- **Auto-Close Rule:** If the requestor does not close the request within **3 to 5 days** after fulfillment, an admin (or a scheduled job) must automatically close it.

---

## 10. Login & Role-Based Redirect
- **No role selector in the Login UI.** The login page should only show email and password fields.
- Based on the user's credentials (role stored in DB), the system should **automatically redirect** to the appropriate dashboard:
  - `employee` → Employee Dashboard
  - `approver` → Approver Dashboard
  - `admin` → Admin/Approver Dashboard
- **Demo account quick-fill buttons are retained** for convenience but should NOT show role labels prominently.

---

## 11. Nila Voice Activation (Siri-like)
- When the user opens the browser and says **"Hey Nila"**, **"Hi Nila"**, **"Hello Nila"**, or just **"Nila"**:
  - Nila should appear with a **Siri-like blinking/pulsing orb animation**.
  - The orb should glow and pulse in blue/purple gradients while listening.
  - After the wake word, Nila listens for a command, processes it, and responds.
- The voice must be **converted to text, sent to the agent, and tickets must be created** from voice commands.

---

## 12. Bug Fixes Required
- **Export PDF & Excel:** Fix issues with PDF and Excel export (ensure auth token is passed, proper file download handling).
- **Dropdown text visibility:** Fix color issue in dropdowns — text must be visible (dark background + light text in dark theme).
- **Date filter:** Ensure filter by date range works properly on the request register.
- **Speech-to-text:** Fix the issue where speech is converted to text but not sent to the agent to create tickets.
