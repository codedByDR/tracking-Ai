"""
Employee Dashboard page.
Shows submitted requests, their statuses, and quick-action cards.
"""

from __future__ import annotations

from nicegui import ui

from components.navbar import render_navbar

# ── Mock data (replace with API calls) ───────────────────────────────────────
MOCK_REQUESTS = [
    {
        "ref": "WA-20260309-1042",
        "title": "Request VPN Access",
        "category": "System & Application Access",
        "status": "approved",
        "priority": "standard",
        "created": "2026-03-07",
        "sla": "2026-03-08",
    },
    {
        "ref": "WA-20260309-2187",
        "title": "New Laptop — Dell XPS 15",
        "category": "Hardware & Equipment",
        "status": "in_review",
        "priority": "standard",
        "created": "2026-03-08",
        "sla": "2026-03-09",
    },
    {
        "ref": "WA-20260309-3301",
        "title": "Book Conference Room B",
        "category": "Facilities & Workspace",
        "status": "pending",
        "priority": "low",
        "created": "2026-03-09",
        "sla": "2026-03-10",
    },
    {
        "ref": "WA-20260309-4455",
        "title": "Broken Monitor Replacement",
        "category": "Hardware & Equipment",
        "status": "completed",
        "priority": "urgent",
        "created": "2026-03-05",
        "sla": "2026-03-05",
    },
]

STATUS_LABELS = {
    "pending": ("Pending", "status-pending"),
    "in_review": ("In Review", "status-in_review"),
    "approved": ("Approved", "status-approved"),
    "rejected": ("Rejected", "status-rejected"),
    "completed": ("Completed", "status-completed"),
    "cancelled": ("Cancelled", "status-cancelled"),
}

PRIORITY_LABELS = {
    "urgent": ("Urgent", "priority-urgent"),
    "standard": ("Standard", "priority-standard"),
    "low": ("Low", "priority-low"),
}

CATEGORY_ICONS = {
    "System & Application Access": "lock",
    "Hardware & Equipment": "computer",
    "Facilities & Workspace": "meeting_room",
    "General Services": "support_agent",
    "Visitor & Guest Access": "badge",
}


def _status_badge(status: str) -> None:
    label, css = STATUS_LABELS.get(status, (status, ""))
    ui.badge(label).classes(f"text-xs font-medium px-2 py-0.5 rounded-full {css}")


def _priority_badge(priority: str) -> None:
    label, css = PRIORITY_LABELS.get(priority, (priority, ""))
    ui.badge(label).classes(f"text-xs font-medium px-2 py-0.5 rounded-full {css}")


def _kpi_card(icon: str, label: str, value: str, color: str) -> None:
    color_map = {
        "blue": ("bg-sky-50", "text-sky-600", "border-sky-500"),
        "yellow": ("bg-amber-50", "text-amber-600", "border-amber-500"),
        "green": ("bg-emerald-50", "text-emerald-600", "border-emerald-500"),
        "red": ("bg-rose-50", "text-rose-600", "border-rose-500"),
    }
    bg, text_color, border = color_map.get(color, ("bg-gray-50", "text-gray-600", "border-gray-500"))
    
    with ui.card().classes(f"card-shadow card-hover rounded-2xl p-4 flex-1 min-w-[100px] sm:min-w-[140px] border-t-4 {border} {bg}"):
        with ui.column().classes("gap-2"):
            ui.label(label).classes("text-xs text-gray-500 font-bold uppercase tracking-tight whitespace-nowrap")
            ui.label(value).classes("text-2xl sm:text-3xl font-bold text-gray-900")
            ui.icon(icon, size="32px").classes(f"{text_color} opacity-70")


def _request_row(req: dict) -> None:
    icon = CATEGORY_ICONS.get(req["category"], "description")
    with ui.card().classes(
        "card-shadow card-hover rounded-2xl p-5 hover:shadow-lg transition-all cursor-pointer w-full border border-gray-100"
    ).on("click", lambda r=req: ui.navigate.to(f"/requests/{r['ref']}")):
        with ui.row().classes("items-center gap-5 w-full"):
            with ui.element("div").classes("w-14 h-14 rounded-xl bg-gradient-to-br from-sky-100 to-blue-100 flex items-center justify-center shrink-0"):
                ui.icon(icon, size="28px").classes("text-blue-600")
            with ui.column().classes("flex-1 gap-1"):
                with ui.row().classes("items-center gap-2"):
                    ui.label(req["title"]).classes("font-bold text-gray-900 text-base")
                    _status_badge(req["status"])
                    _priority_badge(req["priority"])
                with ui.row().classes("items-center gap-3 text-xs text-gray-500 font-medium"):
                    ui.label(f"#{req['ref']}").classes("font-mono text-gray-600")
                    ui.label("·")
                    ui.label(req["category"])
                    ui.label("·")
                    ui.label(f"Created {req['created']}")
            with ui.column().classes("items-end gap-2 shrink-0"):
                ui.label("SLA Deadline").classes("text-xs text-gray-500 font-medium")
                ui.label(req["sla"]).classes("text-sm font-bold text-gray-800")


def register() -> None:
    @ui.page("/dashboard")
    def dashboard_page() -> None:
        render_navbar("dashboard")

        with ui.column().classes("w-full max-w-6xl mx-auto px-4 sm:px-6 py-6 gap-6"):

            # ── Welcome banner ─────────────────────────────────────────────────
            with ui.card().classes(
                "card-shadow rounded-3xl p-6 sm:p-8 bg-gradient-to-r from-sky-500 via-blue-500 to-indigo-600 text-white w-full overflow-hidden relative"
            ):
                # Decorative elements
                with ui.element("div").classes("absolute -top-20 -right-20 w-60 h-60 rounded-full bg-blue-400 opacity-30"):
                    pass
                with ui.element("div").classes("absolute -bottom-10 -left-10 w-40 h-40 rounded-full bg-cyan-300 opacity-20"):
                    pass
                
                with ui.row().classes("items-center justify-between w-full relative z-10 gap-4 flex-wrap sm:flex-nowrap"):
                    with ui.column().classes("gap-2 sm:gap-3"):
                        with ui.row().classes("items-center gap-2"):
                            ui.label("👋").classes("text-4xl sm:text-5xl")
                            ui.label("Good morning, Alex!").classes("text-xl sm:text-3xl font-bold break-words")
                        ui.label(
                            "Welcome back! You have 2 requests awaiting action and 1 pending approval."
                        ).classes("text-sm sm:text-base text-blue-50 font-medium break-words")
                        ui.button(
                            "Submit New Request",
                            icon="add_circle_outline",
                            on_click=lambda: ui.navigate.to("/submit"),
                        ).classes(
                            "mt-2 bg-white text-blue-600 font-bold rounded-xl px-4 sm:px-6 py-2 sm:py-3 text-sm hover:shadow-lg hover:scale-105 whitespace-nowrap"
                        ).props("no-caps")
                    ui.icon("smart_toy", size="80px").classes("text-blue-200 opacity-40 shrink-0 hidden sm:block")


            # ── KPI cards ──────────────────────────────────────────────────────
            with ui.row().classes("w-full gap-3 sm:gap-4 flex-wrap"):
                _kpi_card("list_alt", "Total Requests", "12", "blue")
                _kpi_card("pending_actions", "Pending", "3", "yellow")
                _kpi_card("check_circle", "Completed", "8", "green")
                _kpi_card("cancel", "Rejected", "1", "red")

            # ── Quick actions ──────────────────────────────────────────────────
            with ui.column().classes("w-full gap-4"):
                ui.label("Quick Actions").classes("text-lg sm:text-xl font-bold text-gray-900 break-words")
                with ui.row().classes("gap-2 sm:gap-4 flex-wrap"):
                    for label, icon, path in [
                        ("System Access", "lock_outline", "/submit?category=system_access"),
                        ("Equipment", "computer", "/submit?category=hardware_equipment"),
                        ("Book Room", "meeting_room", "/submit?category=facilities_workspace"),
                        ("HR Support", "support_agent", "/submit?category=general_services"),
                        ("Visitor", "badge", "/submit?category=visitor_guest_access"),
                    ]:
                        with ui.card().classes(
                            "card-shadow card-hover rounded-xl p-3 sm:p-4 flex flex-col items-center gap-2 cursor-pointer "
                            "hover:shadow-lg border border-gray-100 flex-1 min-w-[70px] sm:min-w-[90px] transition-all"
                        ).on("click", lambda p=path: ui.navigate.to(p)):
                            with ui.element("div").classes("w-10 h-10 rounded-lg bg-gradient-to-br from-sky-100 to-blue-100 flex items-center justify-center"):
                                ui.icon(icon, size="20px").classes("text-blue-600")
                            ui.label(label).classes("text-xs font-semibold text-gray-800 text-center break-words")

            # ── AI Assistant chat bubble ───────────────────────────────────────
            with ui.card().classes(
                "card-shadow rounded-2xl p-6 bg-gradient-to-br from-purple-50 to-indigo-50 border-l-4 border-indigo-500 w-full"
            ):
                with ui.row().classes("items-start gap-4"):
                    with ui.avatar(color="indigo-600", text_color="white", size="48px"):
                        ui.icon("smart_toy", size="24px")
                    with ui.column().classes("flex-1 gap-2"):
                        ui.label("AI Assistant").classes("text-base font-bold text-indigo-900")
                        ui.label(
                            "💡 Your laptop request is in review. Estimated resolution: 2 days. Would you like me to send a follow-up?"
                        ).classes("text-sm text-gray-700 leading-relaxed")
                        ui.button(
                            "Chat with AI",
                            icon="chat_bubble_outline",
                            on_click=lambda: ui.notify("Chat feature coming soon!", type="info")
                        ).classes(
                            "bg-indigo-600 text-white rounded-lg px-4 py-2 text-sm font-semibold hover:shadow-lg hover:scale-105"
                        ).props("no-caps")

            # ── Request list ───────────────────────────────────────────────────
            with ui.column().classes("w-full gap-4"):
                with ui.row().classes("items-center justify-between w-full"):
                    ui.label("My Requests").classes("text-xl font-bold text-gray-900")
                    ui.button("View All", icon="arrow_forward", on_click=lambda: None).props(
                        "flat no-caps"
                    ).classes("text-blue-600 text-sm font-semibold hover:bg-blue-50")

                for req in MOCK_REQUESTS:
                    _request_row(req)
