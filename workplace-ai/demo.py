"""
WorkplaceAI — Standalone Demo
==============================
Runs the full NiceGUI UI with live Groq AI chat.
No database or Keycloak required.

Install:
    pip install nicegui groq

Run:
    python workplace-ai/demo.py

Then open: http://localhost:8080
"""

from __future__ import annotations

import os
from groq import Groq

from nicegui import ui

# ── Groq client ───────────────────────────────────────────────────────────────
GROQ_API_KEY = os.getenv(
    "GROQ_API_KEY",
    "your-groq-api-key-here",
)
groq_client = Groq(api_key=GROQ_API_KEY)

# ── Mock data ─────────────────────────────────────────────────────────────────
MOCK_REQUESTS = [
    {"ref": "WA-20260309-1042", "title": "Request VPN Access", "category": "System & Application Access", "status": "approved", "priority": "standard", "created": "2026-03-07", "sla": "2026-03-08"},
    {"ref": "WA-20260309-2187", "title": "New Laptop — Dell XPS 15", "category": "Hardware & Equipment", "status": "in_review", "priority": "standard", "created": "2026-03-08", "sla": "2026-03-09"},
    {"ref": "WA-20260309-3301", "title": "Book Conference Room B", "category": "Facilities & Workspace", "status": "pending", "priority": "low", "created": "2026-03-09", "sla": "2026-03-10"},
    {"ref": "WA-20260309-4455", "title": "Broken Monitor Replacement", "category": "Hardware & Equipment", "status": "completed", "priority": "urgent", "created": "2026-03-05", "sla": "2026-03-05"},
]

MOCK_PENDING = [
    {"ref": "WA-20260309-2187", "title": "New Laptop — Dell XPS 15", "requester": "Sarah Johnson", "department": "Engineering", "priority": "standard", "description": "My current laptop is 4 years old and struggling with our new dev tools."},
    {"ref": "WA-20260309-5512", "title": "Access to Salesforce CRM", "requester": "Michael Chen", "department": "Sales", "priority": "urgent", "description": "Starting a new client project and need Salesforce access."},
]

STATUS_CSS = {
    "pending": "background:#fef3c7;color:#92400e",
    "in_review": "background:#dbeafe;color:#1e40af",
    "approved": "background:#d1fae5;color:#065f46",
    "rejected": "background:#fee2e2;color:#991b1b",
    "completed": "background:#f3f4f6;color:#374151",
}

PRIORITY_CSS = {
    "urgent": "background:#fee2e2;color:#991b1b",
    "standard": "background:#dbeafe;color:#1e40af",
    "low": "background:#f3f4f6;color:#6b7280",
}

CATEGORIES = [
    ("system_access", "System & Application Access", "lock"),
    ("hardware_equipment", "Hardware & Equipment", "computer"),
    ("facilities_workspace", "Facilities & Workspace", "meeting_room"),
    ("general_services", "General Services", "support_agent"),
    ("visitor_guest_access", "Visitor & Guest Access", "badge"),
]

# ── Global CSS ────────────────────────────────────────────────────────────────
ui.add_head_html("""
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
""", shared=True)
ui.add_head_html("""
<style>
  * { font-family: 'Inter', sans-serif; }
  body { background: #f8fafc; margin: 0; }
  .card { background: white; border-radius: 12px; box-shadow: 0 1px 3px rgba(0,0,0,0.08); }
  .badge { display:inline-block; padding:2px 10px; border-radius:9999px; font-size:11px; font-weight:600; }
  .nav-link { padding:8px 16px; border-radius:8px; font-size:14px; font-weight:500; cursor:pointer; }
  .nav-link:hover { background:#f1f5f9; }
  .nav-active { background:#eff6ff; color:#2563eb; }
  .hero { background: linear-gradient(135deg, #2563eb, #4f46e5); border-radius:16px; color:white; padding:28px; }
  .kpi { background:white; border-radius:12px; padding:20px; box-shadow:0 1px 3px rgba(0,0,0,0.08); flex:1; min-width:140px; }
  .quick-action { background:white; border-radius:12px; padding:16px; box-shadow:0 1px 3px rgba(0,0,0,0.08); cursor:pointer; display:flex; align-items:center; gap:12px; }
  .quick-action:hover { box-shadow:0 4px 12px rgba(0,0,0,0.10); }
  .req-card { background:white; border-radius:12px; padding:16px; box-shadow:0 1px 3px rgba(0,0,0,0.08); cursor:pointer; }
  .req-card:hover { box-shadow:0 4px 12px rgba(0,0,0,0.10); }
  .chat-bubble-user { background:#2563eb; color:white; border-radius:12px 12px 2px 12px; padding:10px 14px; max-width:80%; align-self:flex-end; font-size:14px; }
  .chat-bubble-ai { background:#f1f5f9; color:#1f2937; border-radius:12px 12px 12px 2px; padding:10px 14px; max-width:80%; align-self:flex-start; font-size:14px; }
  .step-circle { width:32px; height:32px; border-radius:50%; display:flex; align-items:center; justify-content:center; font-size:13px; font-weight:700; }
  .approval-card { background:white; border-radius:12px; padding:20px; box-shadow:0 1px 3px rgba(0,0,0,0.08); border-left:4px solid; }
</style>
""", shared=True)


# ── Navbar ────────────────────────────────────────────────────────────────────
def navbar(active: str = "dashboard") -> None:
    with ui.header(elevated=False).style(
        "background:white; border-bottom:1px solid #e2e8f0; padding:0 24px; height:64px; display:flex; align-items:center; justify-content:space-between;"
    ):
        with ui.row().style("align-items:center; gap:12px;"):
            ui.icon("business", size="28px").style("color:#2563eb")
            ui.label("WorkplaceAI").style("font-size:20px; font-weight:700; color:#2563eb")

        with ui.row().style("align-items:center; gap:4px;"):
            for label, icon, path in [
                ("Dashboard", "dashboard", "/"),
                ("New Request", "add_circle", "/submit"),
                ("Manager", "supervisor_account", "/manager"),
                ("Admin", "analytics", "/admin"),
                ("AI Chat", "smart_toy", "/chat"),
            ]:
                is_active = active == label.lower().replace(" ", "_")
                cls = "nav-link nav-active" if is_active else "nav-link"
                ui.button(label, icon=icon, on_click=lambda p=path: ui.navigate.to(p)).classes(cls).props("flat no-caps")

        with ui.row().style("align-items:center; gap:8px;"):
            ui.icon("notifications", size="24px").style("color:#6b7280; cursor:pointer;")
            with ui.element("div").style("width:36px;height:36px;border-radius:50%;background:#2563eb;display:flex;align-items:center;justify-content:center;color:white;font-weight:700;font-size:14px;"):
                ui.label("A")


# ── Dashboard ─────────────────────────────────────────────────────────────────
@ui.page("/")
def dashboard() -> None:
    navbar("dashboard")
    with ui.column().style("max-width:1100px; margin:0 auto; padding:32px 24px; gap:24px;"):

        # Hero
        with ui.element("div").classes("hero"):
            with ui.row().style("align-items:center; justify-content:space-between; width:100%;"):
                with ui.column().style("gap:8px;"):
                    ui.label("Good morning, Alex 👋").style("font-size:24px; font-weight:700;")
                    ui.label("You have 2 requests awaiting action.").style("color:rgba(255,255,255,0.8); font-size:14px;")
                    ui.button("Submit New Request", icon="add", on_click=lambda: ui.navigate.to("/submit")).style(
                        "margin-top:12px; background:white; color:#2563eb; font-weight:600; border-radius:8px; padding:8px 20px;"
                    ).props("no-caps")
                ui.icon("smart_toy", size="80px").style("color:rgba(255,255,255,0.3);")

        # KPIs
        with ui.row().style("gap:16px; flex-wrap:wrap;"):
            for label, value, border_color in [
                ("Total Requests", "12", "#2563eb"),
                ("Pending", "3", "#eab308"),
                ("Completed", "8", "#16a34a"),
                ("Rejected", "1", "#dc2626"),
            ]:
                with ui.element("div").classes("kpi").style(f"border-left:4px solid {border_color};"):
                    ui.label(label).style("font-size:12px; color:#6b7280; font-weight:500; text-transform:uppercase; letter-spacing:0.05em;")
                    ui.label(value).style("font-size:32px; font-weight:700; color:#1f2937; margin-top:4px;")

        # Quick actions
        with ui.column().style("gap:12px;"):
            ui.label("Quick Actions").style("font-size:18px; font-weight:600; color:#374151;")
            with ui.row().style("gap:12px; flex-wrap:wrap;"):
                for label, icon, path in [
                    ("Request System Access", "lock", "/submit"),
                    ("Request Equipment", "computer", "/submit"),
                    ("Book a Room", "meeting_room", "/submit"),
                    ("HR Support", "support_agent", "/submit"),
                    ("Register Visitor", "badge", "/submit"),
                ]:
                    with ui.element("div").classes("quick-action").on("click", lambda p=path: ui.navigate.to(p)):
                        ui.icon(icon, size="24px").style("color:#2563eb;")
                        ui.label(label).style("font-size:13px; font-weight:500; color:#374151;")

        # AI bubble
        with ui.element("div").style("background:#eef2ff; border:1px solid #c7d2fe; border-radius:12px; padding:16px;"):
            with ui.row().style("align-items:center; gap:12px;"):
                with ui.element("div").style("width:40px;height:40px;border-radius:50%;background:#4f46e5;display:flex;align-items:center;justify-content:center;"):
                    ui.icon("smart_toy", size="20px").style("color:white;")
                with ui.column().style("flex:1; gap:4px;"):
                    ui.label("AI Assistant").style("font-size:13px; font-weight:600; color:#4338ca;")
                    ui.label("Hi Alex! Your laptop request is in review. Would you like me to check the ETA?").style("font-size:13px; color:#374151;")
                ui.button("Ask AI", icon="chat", on_click=lambda: ui.navigate.to("/chat")).style(
                    "background:#4f46e5; color:white; border-radius:8px; padding:8px 16px; font-size:13px;"
                ).props("no-caps")

        # Request list
        with ui.column().style("gap:12px;"):
            ui.label("My Requests").style("font-size:18px; font-weight:600; color:#374151;")
            for req in MOCK_REQUESTS:
                with ui.element("div").classes("req-card"):
                    with ui.row().style("align-items:center; gap:12px;"):
                        ui.icon("description", size="22px").style("color:#2563eb; flex-shrink:0;")
                        with ui.column().style("flex:1; gap:4px;"):
                            with ui.row().style("align-items:center; gap:8px; flex-wrap:wrap;"):
                                ui.label(req["title"]).style("font-weight:600; font-size:14px; color:#1f2937;")
                                ui.element("span").classes("badge").style(STATUS_CSS.get(req["status"], "")).text = req["status"].replace("_", " ").title()
                                ui.element("span").classes("badge").style(PRIORITY_CSS.get(req["priority"], "")).text = req["priority"].capitalize()
                            ui.label(f"{req['ref']} · {req['category']} · {req['created']}").style("font-size:12px; color:#9ca3af;")
                        with ui.column().style("align-items:flex-end; gap:2px; flex-shrink:0;"):
                            ui.label("SLA").style("font-size:11px; color:#9ca3af;")
                            ui.label(req["sla"]).style("font-size:12px; font-weight:500; color:#374151;")


# ── Submit Request ────────────────────────────────────────────────────────────
@ui.page("/submit")
def submit_request() -> None:
    navbar("new_request")
    state = {"step": 1, "category": None, "title": "", "description": "", "priority": "standard"}
    container = ui.column().style("max-width:720px; margin:0 auto; padding:32px 24px; gap:24px;")

    def step_indicator(current: int) -> None:
        steps = ["Select Category", "Request Details", "Review & Submit"]
        with ui.row().style("align-items:center; gap:8px; width:100%;"):
            for i, label in enumerate(steps, 1):
                done = i < current
                active = i == current
                bg = "#2563eb" if active else ("#22c55e" if done else "#e5e7eb")
                color = "white" if (active or done) else "#6b7280"
                with ui.row().style("align-items:center; gap:8px;"):
                    with ui.element("div").classes("step-circle").style(f"background:{bg}; color:{color};"):
                        ui.icon("check", size="16px") if done else ui.label(str(i))
                    ui.label(label).style(f"font-size:13px; {'font-weight:600; color:#2563eb;' if active else 'color:#6b7280;'}")
                if i < len(steps):
                    ui.element("div").style("flex:1; height:1px; background:#e5e7eb;")

    def render() -> None:
        container.clear()
        with container:
            if state["step"] == 1:
                step_indicator(1)
                ui.label("What type of request?").style("font-size:22px; font-weight:700; color:#1f2937;")
                for cat_id, cat_label, icon in CATEGORIES:
                    with ui.element("div").style(
                        "background:white; border-radius:12px; padding:16px; box-shadow:0 1px 3px rgba(0,0,0,0.08); cursor:pointer; display:flex; align-items:center; gap:16px; border:2px solid transparent;"
                    ).on("click", lambda c=cat_id: _pick(c)):
                        with ui.element("div").style("width:48px;height:48px;border-radius:10px;background:#eff6ff;display:flex;align-items:center;justify-content:center;flex-shrink:0;"):
                            ui.icon(icon, size="24px").style("color:#2563eb;")
                        with ui.column().style("gap:2px;"):
                            ui.label(cat_label).style("font-weight:600; font-size:14px; color:#1f2937;")
                        ui.icon("chevron_right", size="20px").style("color:#9ca3af; margin-left:auto;")

            elif state["step"] == 2:
                step_indicator(2)
                ui.label("Describe your request").style("font-size:22px; font-weight:700; color:#1f2937;")
                with ui.element("div").classes("card").style("padding:24px; display:flex; flex-direction:column; gap:16px;"):
                    title_in = ui.input("Request Title *", placeholder="e.g. Request VPN access", value=state["title"]).style("width:100%;").props("outlined")
                    desc_in = ui.textarea("Description *", placeholder="Provide details...", value=state["description"]).style("width:100%;").props("outlined rows=4")
                    with ui.row().style("align-items:center; gap:12px;"):
                        ui.label("Priority:").style("font-size:13px; font-weight:500; color:#374151;")
                        pri = ui.select({"low": "Low", "standard": "Standard", "urgent": "Urgent"}, value=state["priority"]).style("width:160px;").props("outlined dense")
                    with ui.row().style("align-items:center; gap:12px;"):
                        ui.button("✨ AI Triage", on_click=lambda: _ai_triage(desc_in.value)).style(
                            "background:#4f46e5; color:white; border-radius:8px; padding:8px 16px; font-size:13px;"
                        ).props("no-caps")
                        ui.label("Let AI classify your request").style("font-size:12px; color:#9ca3af;")
                with ui.row().style("justify-content:space-between; width:100%;"):
                    ui.button("← Back", on_click=lambda: _go(1)).props("flat no-caps").style("color:#6b7280;")
                    ui.button("Review Request →", on_click=lambda: _proceed(title_in.value, desc_in.value, pri.value)).style(
                        "background:#2563eb; color:white; border-radius:8px; padding:10px 24px; font-weight:600;"
                    ).props("no-caps")

            else:
                step_indicator(3)
                ui.label("Review your request").style("font-size:22px; font-weight:700; color:#1f2937;")
                with ui.element("div").classes("card").style("padding:24px;"):
                    for label, value in [
                        ("Category", next((c[1] for c in CATEGORIES if c[0] == state["category"]), "—")),
                        ("Title", state["title"] or "—"),
                        ("Priority", state["priority"].capitalize()),
                        ("Description", state["description"] or "—"),
                    ]:
                        with ui.row().style("align-items:flex-start; gap:16px; padding:12px 0; border-bottom:1px solid #f3f4f6;"):
                            ui.label(label).style("font-size:13px; font-weight:500; color:#6b7280; width:100px; flex-shrink:0;")
                            ui.label(value).style("font-size:13px; color:#1f2937; flex:1;")
                with ui.row().style("justify-content:space-between; width:100%;"):
                    ui.button("← Back", on_click=lambda: _go(2)).props("flat no-caps").style("color:#6b7280;")
                    ui.button("✅ Submit Request", on_click=_submit).style(
                        "background:#16a34a; color:white; border-radius:8px; padding:10px 24px; font-weight:600;"
                    ).props("no-caps")

    def _pick(cat: str) -> None:
        state["category"] = cat
        _go(2)

    def _go(step: int) -> None:
        state["step"] = step
        render()

    def _proceed(title: str, desc: str, priority: str) -> None:
        state["title"] = title
        state["description"] = desc
        state["priority"] = priority
        _go(3)

    def _ai_triage(desc: str) -> None:
        if not desc.strip():
            ui.notify("Please enter a description first", type="warning", position="top")
            return
        try:
            resp = groq_client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": "You are a workplace request triage assistant. Given a description, respond with a JSON object: {\"category\": \"...\", \"priority\": \"urgent|standard|low\", \"suggested_title\": \"...\"}. Categories: system_access, hardware_equipment, facilities_workspace, general_services, visitor_guest_access."},
                    {"role": "user", "content": desc},
                ],
                temperature=0.1,
                max_tokens=200,
            )
            import json, re
            text = resp.choices[0].message.content
            match = re.search(r'\{.*\}', text, re.DOTALL)
            if match:
                data = json.loads(match.group())
                ui.notify(
                    f"AI suggests: {data.get('category','?')} · {data.get('priority','?')} · \"{data.get('suggested_title','')}\"",
                    type="positive",
                    position="top",
                    timeout=6000,
                )
        except Exception as e:
            ui.notify(f"AI triage error: {e}", type="negative", position="top")

    def _submit() -> None:
        ui.notify("✅ Request submitted! Reference: WA-20260309-9999", type="positive", position="top", timeout=5000)
        ui.navigate.to("/")

    render()


# ── Manager Dashboard ─────────────────────────────────────────────────────────
@ui.page("/manager")
def manager() -> None:
    navbar("manager")
    with ui.column().style("max-width:1100px; margin:0 auto; padding:32px 24px; gap:24px;"):
        with ui.row().style("align-items:center; justify-content:space-between; width:100%;"):
            with ui.column().style("gap:4px;"):
                ui.label("Approval Queue").style("font-size:24px; font-weight:700; color:#1f2937;")
                ui.label(f"{len(MOCK_PENDING)} requests awaiting your decision").style("font-size:13px; color:#6b7280;")
            ui.button("Manage Delegations", icon="swap_horiz", on_click=lambda: _delegation_dialog()).style(
                "background:white; border:1px solid #d1d5db; color:#374151; border-radius:8px; padding:8px 16px; font-size:13px;"
            ).props("no-caps")

        with ui.row().style("gap:16px; flex-wrap:wrap;"):
            for label, value, color in [("Pending", str(len(MOCK_PENDING)), "#eab308"), ("Approved Today", "5", "#16a34a"), ("Rejected Today", "1", "#dc2626"), ("SLA Breached", "0", "#f97316")]:
                with ui.element("div").classes("kpi").style(f"border-left:4px solid {color};"):
                    ui.label(label).style("font-size:11px; color:#6b7280; font-weight:500; text-transform:uppercase;")
                    ui.label(value).style("font-size:28px; font-weight:700; color:#1f2937; margin-top:4px;")

        for req in MOCK_PENDING:
            border = "#dc2626" if req["priority"] == "urgent" else "#2563eb"
            with ui.element("div").classes("approval-card").style(f"border-left-color:{border};"):
                with ui.column().style("gap:12px;"):
                    with ui.row().style("align-items:flex-start; justify-content:space-between; width:100%;"):
                        with ui.column().style("gap:4px;"):
                            with ui.row().style("align-items:center; gap:8px;"):
                                ui.label(req["title"]).style("font-weight:600; font-size:15px; color:#1f2937;")
                                ui.element("span").classes("badge").style(PRIORITY_CSS.get(req["priority"], "")).text = req["priority"].capitalize()
                            ui.label(f"{req['ref']} · {req['requester']} · {req['department']}").style("font-size:12px; color:#9ca3af;")
                        ui.label("SLA: Today").style("font-size:12px; font-weight:600; color:#dc2626;" if req["priority"] == "urgent" else "font-size:12px; color:#6b7280;")
                    ui.label(req["description"]).style("font-size:13px; color:#4b5563; background:#f9fafb; border-radius:8px; padding:12px;")
                    with ui.row().style("gap:12px;"):
                        ui.button("✅ Approve", on_click=lambda r=req: ui.notify(f"Approved {r['ref']}", type="positive", position="top")).style(
                            "background:#16a34a; color:white; border-radius:8px; padding:8px 20px; font-size:13px; font-weight:600;"
                        ).props("no-caps")
                        ui.button("❌ Reject", on_click=lambda r=req: ui.notify(f"Rejected {r['ref']}", type="negative", position="top")).style(
                            "background:#fee2e2; color:#dc2626; border:1px solid #fca5a5; border-radius:8px; padding:8px 20px; font-size:13px; font-weight:600;"
                        ).props("no-caps")

    def _delegation_dialog() -> None:
        with ui.dialog() as d, ui.card().style("padding:24px; width:440px; gap:16px;"):
            ui.label("Manage Approval Delegations").style("font-size:18px; font-weight:600; color:#1f2937;")
            ui.input("Delegate (name or email)").style("width:100%;").props("outlined")
            with ui.row().style("gap:12px; width:100%;"):
                ui.input("From Date").style("flex:1;").props("outlined type=date")
                ui.input("Until Date").style("flex:1;").props("outlined type=date")
            ui.textarea("Reason (optional)").style("width:100%;").props("outlined rows=2")
            with ui.row().style("justify-content:flex-end; gap:12px;"):
                ui.button("Cancel", on_click=d.close).props("flat no-caps")
                ui.button("Create Delegation", on_click=lambda: (d.close(), ui.notify("Delegation created", type="positive", position="top"))).style(
                    "background:#2563eb; color:white; border-radius:8px; padding:8px 16px; font-size:13px;"
                ).props("no-caps")
        d.open()


# ── Admin Dashboard ───────────────────────────────────────────────────────────
@ui.page("/admin")
def admin() -> None:
    navbar("admin")
    with ui.column().style("max-width:1200px; margin:0 auto; padding:32px 24px; gap:24px;"):
        with ui.row().style("align-items:center; justify-content:space-between; width:100%;"):
            with ui.column().style("gap:4px;"):
                ui.label("Admin Analytics").style("font-size:24px; font-weight:700; color:#1f2937;")
                ui.label("System-wide request metrics and SLA compliance").style("font-size:13px; color:#6b7280;")
            ui.button("📥 Export Report", on_click=lambda: ui.notify("Report download started", type="positive", position="top")).style(
                "background:#2563eb; color:white; border-radius:8px; padding:10px 20px; font-size:13px; font-weight:600;"
            ).props("no-caps")

        with ui.row().style("gap:16px; flex-wrap:wrap;"):
            for label, value, sub, color in [
                ("Total Requests", "1,284", "This month", "#2563eb"),
                ("Avg Resolution", "18.4h", "vs 24h SLA", "#16a34a"),
                ("SLA Compliance", "94.2%", "+2.1% vs last month", "#059669"),
                ("Open Requests", "47", "Across all categories", "#eab308"),
                ("Escalated", "3", "Require attention", "#dc2626"),
            ]:
                with ui.element("div").classes("kpi").style(f"border-top:4px solid {color};"):
                    ui.label(label).style("font-size:11px; color:#6b7280; font-weight:500; text-transform:uppercase; letter-spacing:0.05em;")
                    ui.label(value).style("font-size:28px; font-weight:700; color:#1f2937; margin-top:4px;")
                    ui.label(sub).style("font-size:11px; color:#9ca3af;")

        with ui.row().style("gap:24px; width:100%;"):
            with ui.element("div").classes("card").style("padding:20px; flex:1;"):
                ui.label("Requests by Category").style("font-size:14px; font-weight:600; color:#374151; margin-bottom:16px;")
                for cat, count, color in [("System Access", 312, "#2563eb"), ("Hardware", 287, "#4f46e5"), ("Facilities", 241, "#7c3aed"), ("General Services", 198, "#db2777"), ("Visitor Access", 246, "#0891b2")]:
                    pct = round(count / 1284 * 100)
                    with ui.column().style("gap:4px; margin-bottom:12px;"):
                        with ui.row().style("justify-content:space-between;"):
                            ui.label(cat).style("font-size:12px; color:#4b5563;")
                            ui.label(f"{count} ({pct}%)").style("font-size:12px; font-weight:500; color:#374151;")
                        with ui.element("div").style("width:100%; background:#f3f4f6; border-radius:9999px; height:8px;"):
                            ui.element("div").style(f"width:{pct}%; background:{color}; height:8px; border-radius:9999px;")

            with ui.element("div").classes("card").style("padding:20px; flex:1;"):
                ui.label("SLA Compliance by Department").style("font-size:14px; font-weight:600; color:#374151; margin-bottom:16px;")
                for dept, pct, color in [("Engineering", 97, "#16a34a"), ("Sales", 91, "#16a34a"), ("HR", 95, "#16a34a"), ("Finance", 88, "#eab308"), ("Operations", 82, "#f97316")]:
                    with ui.column().style("gap:4px; margin-bottom:12px;"):
                        with ui.row().style("justify-content:space-between;"):
                            ui.label(dept).style("font-size:12px; color:#4b5563;")
                            ui.label(f"{pct}%").style(f"font-size:12px; font-weight:600; color:{color};")
                        with ui.element("div").style("width:100%; background:#f3f4f6; border-radius:9999px; height:8px;"):
                            ui.element("div").style(f"width:{pct}%; background:{color}; height:8px; border-radius:9999px;")


# ── AI Chat ───────────────────────────────────────────────────────────────────
@ui.page("/chat")
def chat_page() -> None:
    navbar("ai_chat")
    history: list[dict] = []

    with ui.column().style("max-width:800px; margin:0 auto; padding:32px 24px; gap:0; height:calc(100vh - 64px);"):
        with ui.element("div").classes("card").style("padding:20px; margin-bottom:16px;"):
            with ui.row().style("align-items:center; gap:12px;"):
                with ui.element("div").style("width:48px;height:48px;border-radius:50%;background:linear-gradient(135deg,#4f46e5,#7c3aed);display:flex;align-items:center;justify-content:center;"):
                    ui.icon("smart_toy", size="24px").style("color:white;")
                with ui.column().style("gap:2px;"):
                    ui.label("WorkplaceAI Assistant").style("font-size:16px; font-weight:600; color:#1f2937;")
                    ui.label("Powered by Groq · llama-3.3-70b-versatile · 5 languages supported").style("font-size:12px; color:#6b7280;")

        messages_col = ui.column().style("flex:1; overflow-y:auto; gap:12px; padding:4px 0;")

        with messages_col:
            with ui.element("div").classes("chat-bubble-ai"):
                ui.label("Hello! I'm your WorkplaceAI Assistant. I can help you submit requests, check status, or answer questions. How can I help you today?")

        with ui.row().style("gap:12px; margin-top:16px; align-items:center;"):
            msg_input = ui.input(placeholder="Type your message... (e.g. 'I need a new laptop')").style("flex:1;").props("outlined")
            ui.button("Send", icon="send", on_click=lambda: _send()).style(
                "background:#2563eb; color:white; border-radius:8px; padding:10px 20px; font-size:14px; font-weight:600;"
            ).props("no-caps")

    def _send() -> None:
        text = msg_input.value.strip()
        if not text:
            return
        msg_input.value = ""
        history.append({"role": "user", "content": text})

        with messages_col:
            with ui.element("div").style("display:flex; justify-content:flex-end;"):
                with ui.element("div").classes("chat-bubble-user"):
                    ui.label(text)

        try:
            resp = groq_client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": "You are WorkplaceAI Assistant, a helpful workplace support bot. Help employees submit requests, check status, and navigate the system. Be concise and professional."},
                    *history,
                ],
                temperature=0.4,
                max_tokens=400,
            )
            reply = resp.choices[0].message.content
            history.append({"role": "assistant", "content": reply})
            with messages_col:
                with ui.element("div").classes("chat-bubble-ai"):
                    ui.label(reply)
        except Exception as e:
            with messages_col:
                with ui.element("div").classes("chat-bubble-ai").style("background:#fee2e2; color:#991b1b;"):
                    ui.label(f"Error: {e}")


if __name__ in {"__main__", "__mp_main__"}:
    ui.run(
        host="0.0.0.0",
        port=8080,
        title="WorkplaceAI",
        favicon="🏢",
        dark=False,
        reload=False,
    )
