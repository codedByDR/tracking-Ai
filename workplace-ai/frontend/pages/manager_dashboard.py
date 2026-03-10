"""
Manager Dashboard page.
Shows pending approvals queue with approve/reject actions and delegation management.
"""

from __future__ import annotations

from nicegui import ui

from components.navbar import render_navbar

MOCK_PENDING = [
    {
        "ref": "WA-20260309-2187",
        "title": "New Laptop — Dell XPS 15",
        "requester": "Sarah Johnson",
        "department": "Engineering",
        "category": "Hardware & Equipment",
        "priority": "standard",
        "submitted": "2026-03-08",
        "sla": "2026-03-09",
        "description": "My current laptop is 4 years old and struggling with our new dev tools. Requesting a Dell XPS 15 for improved performance.",
    },
    {
        "ref": "WA-20260309-5512",
        "title": "Access to Salesforce CRM",
        "requester": "Michael Chen",
        "department": "Sales",
        "category": "System & Application Access",
        "priority": "urgent",
        "submitted": "2026-03-09",
        "sla": "2026-03-09",
        "description": "Starting a new client project and need Salesforce access to manage the pipeline.",
    },
    {
        "ref": "WA-20260309-6634",
        "title": "Visitor Badge for Client Meeting",
        "requester": "Priya Patel",
        "department": "Business Development",
        "category": "Visitor & Guest Access",
        "priority": "low",
        "submitted": "2026-03-09",
        "sla": "2026-03-10",
        "description": "Registering 3 external visitors for a client meeting on March 11.",
    },
]

PRIORITY_COLORS = {"urgent": "red", "standard": "blue", "low": "gray"}


def register() -> None:
    @ui.page("/manager")
    def manager_page() -> None:
        render_navbar("manager")

        with ui.column().classes("w-full max-w-6xl mx-auto px-4 sm:px-6 py-6 gap-6"):

            # ── Header ─────────────────────────────────────────────────────────
            with ui.column().classes("gap-4 w-full"):
                with ui.row().classes("items-center justify-between w-full gap-4 flex-wrap sm:flex-nowrap"):
                    with ui.column().classes("gap-1 flex-1 min-w-0"):
                        ui.label("Approval Queue").classes("text-2xl sm:text-3xl font-bold text-gray-900 break-words")
                        ui.label(
                            f"{len(MOCK_PENDING)} requests awaiting your decision"
                        ).classes("text-sm text-gray-600 font-medium break-words")
                    ui.button(
                        "Manage Delegations",
                        icon="swap_horiz",
                        on_click=lambda: _show_delegation_dialog(),
                    ).classes(
                        "bg-white border-2 border-gray-300 text-gray-700 rounded-xl px-4 py-2 text-sm font-semibold hover:border-blue-500 hover:text-blue-600 whitespace-nowrap shrink-0"
                    ).props("no-caps")

            # ── KPI row with improved styling ────────────────────────────────────────
            with ui.row().classes("w-full gap-3 sm:gap-4 flex-wrap"):
                kpis = [
                    ("Pending", str(len(MOCK_PENDING)), "yellow", "pending_actions"),
                    ("Approved Today", "5", "green", "check_circle_outline"),
                    ("Rejected Today", "1", "red", "highlight_off"),
                    ("SLA Breached", "0", "orange", "warning_amber"),
                ]
                
                for label, value, color, icon in kpis:
                    color_map = {
                        "yellow": ("from-amber-50 to-yellow-50", "border-yellow-400", "text-yellow-600"),
                        "green": ("from-emerald-50 to-green-50", "border-green-400", "text-green-600"),
                        "red": ("from-rose-50 to-red-50", "border-red-400", "text-red-600"),
                        "orange": ("from-orange-50 to-amber-50", "border-orange-400", "text-orange-600"),
                    }
                    bg_gradient, border, text_color = color_map.get(color, ("from-gray-50 to-slate-50", "border-gray-400", "text-gray-600"))
                    
                    with ui.card().classes(
                        f"card-shadow card-hover rounded-2xl p-4 flex-1 min-w-[100px] sm:min-w-[130px] bg-gradient-to-br {bg_gradient} border-t-4 {border}"
                    ):
                        with ui.column().classes("gap-2"):
                            ui.label(label).classes("text-xs text-gray-600 font-bold uppercase tracking-tight whitespace-nowrap")
                            ui.label(value).classes("text-2xl sm:text-3xl font-bold text-gray-900")
                            ui.icon(icon, size="28px").classes(f"{text_color} opacity-60")

            # ── Pending approvals ──────────────────────────────────────────────
            with ui.column().classes("w-full gap-4"):
                ui.label("Pending Approvals").classes("text-lg sm:text-xl font-bold text-gray-900 break-words")

                for req in MOCK_PENDING:
                    _approval_card(req)

        def _approval_card(req: dict) -> None:
            priority_colors = {"urgent": ("text-rose-600", "bg-rose-50", "border-rose-400"), "standard": ("text-blue-600", "bg-blue-50", "border-blue-400"), "low": ("text-gray-600", "bg-gray-50", "border-gray-400")}
            text_color, bg_color, border_color = priority_colors.get(req["priority"], ("text-gray-600", "bg-gray-50", "border-gray-400"))
            
            with ui.card().classes(
                f"card-shadow card-hover rounded-2xl p-6 w-full border-l-4 {border_color} transition-all"
            ):
                with ui.column().classes("gap-4 w-full"):
                    # Header row
                    with ui.row().classes("items-start justify-between w-full"):
                        with ui.column().classes("gap-2 flex-1"):
                            with ui.row().classes("items-center gap-2"):
                                ui.label(req["title"]).classes(
                                    "font-bold text-gray-900 text-lg"
                                )
                                priority_badge = req["priority"].capitalize()
                                badge_color = "from-rose-100 to-rose-50" if req["priority"] == "urgent" else ("from-blue-100 to-blue-50" if req["priority"] == "standard" else "from-gray-100 to-gray-50")
                                with ui.element("div").classes(f"px-3 py-1 rounded-full text-xs font-bold {text_color} bg-gradient-to-r {badge_color}"):
                                    ui.label(priority_badge).classes("text-xs font-bold")
                            
                            with ui.row().classes("items-center gap-2 text-sm text-gray-600 flex-wrap"):
                                ui.label(f"#{req['ref']}").classes("font-mono text-gray-700 font-semibold")
                                ui.label("·")
                                ui.label(f"📧 {req['requester']}").classes("font-medium")
                                ui.label("·")
                                ui.label(f"🏢 {req['department']}")
                                ui.label("·")
                                ui.label(req["category"])
                        
                        with ui.column().classes("items-end gap-2 shrink-0"):
                            ui.label("SLA Deadline").classes("text-xs text-gray-500 font-semibold")
                            deadline_color = "text-red-600 font-bold" if req["priority"] == "urgent" else "text-gray-700 font-semibold"
                            ui.label(req["sla"]).classes(f"text-sm {deadline_color}")

                    # Description section
                    with ui.element("div").classes(f"p-4 rounded-xl {bg_color} border border-{border_color.split('-')[1]}-200"):
                        ui.label(req["description"]).classes("text-sm text-gray-700 leading-relaxed")

                    # Action buttons with better styling
                    with ui.row().classes("items-center gap-3"):
                        ui.button(
                            "Approve",
                            icon="done_all",
                            on_click=lambda r=req: _approve(r),
                        ).classes(
                            "bg-gradient-to-r from-emerald-500 to-green-600 text-white rounded-xl px-6 py-2 text-sm font-bold hover:shadow-lg hover:scale-105"
                        ).props("no-caps")
                        ui.button(
                            "Reject",
                            icon="close",
                            on_click=lambda r=req: _reject(r),
                        ).classes(
                            "bg-gradient-to-r from-rose-50 to-red-50 text-rose-700 border-2 border-rose-300 rounded-xl px-6 py-2 text-sm font-bold hover:shadow-lg"
                        ).props("no-caps")
                        ui.button(
                            "Request Info",
                            icon="chat_bubble_outline",
                            on_click=lambda: ui.notify("Chat interface coming soon!", type="info"),
                        ).props("flat no-caps").classes("text-gray-600 text-sm hover:bg-gray-100")

        def _approve(req: dict) -> None:
            ui.notify(
                f"✅ Request {req['ref']} approved",
                type="positive",
                position="top",
            )

        def _reject(req: dict) -> None:
            with ui.dialog() as dialog, ui.card().classes("p-6 w-96 gap-4"):
                ui.label("Reject Request").classes("text-lg font-semibold text-gray-800")
                ui.label(req["title"]).classes("text-sm text-gray-500")
                reason = ui.textarea(
                    label="Reason for rejection *",
                    placeholder="Please provide a reason...",
                ).classes("w-full").props("outlined rows=3")
                with ui.row().classes("justify-end gap-3"):
                    ui.button("Cancel", on_click=dialog.close).props("flat no-caps")
                    ui.button(
                        "Confirm Rejection",
                        on_click=lambda: (
                            dialog.close(),
                            ui.notify(
                                f"❌ Request {req['ref']} rejected",
                                type="negative",
                                position="top",
                            ),
                        ),
                    ).classes("bg-red-600 text-white rounded-lg px-4 py-2 text-sm").props("no-caps")
            dialog.open()

        def _show_delegation_dialog() -> None:
            with ui.dialog() as dialog, ui.card().classes("p-6 w-[480px] gap-4"):
                ui.label("Manage Approval Delegations").classes(
                    "text-lg font-semibold text-gray-800"
                )
                ui.label(
                    "Delegate your approval authority to a team member while you are away."
                ).classes("text-sm text-gray-500")
                ui.input(label="Delegate (email or name)").classes("w-full").props("outlined")
                with ui.row().classes("gap-4 w-full"):
                    ui.input(label="From Date").classes("flex-1").props("outlined type=date")
                    ui.input(label="Until Date").classes("flex-1").props("outlined type=date")
                ui.textarea(label="Reason (optional)").classes("w-full").props("outlined rows=2")
                with ui.row().classes("justify-end gap-3"):
                    ui.button("Cancel", on_click=dialog.close).props("flat no-caps")
                    ui.button(
                        "Create Delegation",
                        on_click=lambda: (
                            dialog.close(),
                            ui.notify("Delegation created successfully", type="positive", position="top"),
                        ),
                    ).classes("bg-blue-600 text-white rounded-lg px-4 py-2 text-sm").props("no-caps")
            dialog.open()
