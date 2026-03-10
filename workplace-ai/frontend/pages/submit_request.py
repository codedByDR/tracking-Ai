"""
Request Submission Wizard page.
Multi-step guided form with AI triage and image upload support.
"""

from __future__ import annotations

from nicegui import ui

from components.navbar import render_navbar

CATEGORIES = [
    ("system_access", "System & Application Access", "lock",
     "Request software, VPN, or database access"),
    ("hardware_equipment", "Hardware & Equipment", "computer",
     "Request devices, peripherals, or report equipment issues"),
    ("facilities_workspace", "Facilities & Workspace", "meeting_room",
     "Book rooms, request supplies, or report maintenance issues"),
    ("general_services", "General Services", "support_agent",
     "HR support, travel, catering, or onboarding materials"),
    ("visitor_guest_access", "Visitor & Guest Access", "badge",
     "Register visitors or manage guest Wi-Fi credentials"),
]


def register() -> None:
    @ui.page("/submit")
    def submit_page() -> None:
        render_navbar()

        # ── State ──────────────────────────────────────────────────────────────
        state = {
            "step": 1,
            "category": None,
            "title": "",
            "description": "",
            "priority": "standard",
            "ai_suggestion": None,
        }

        step_container = ui.column().classes("w-full max-w-3xl mx-auto px-4 sm:px-6 py-6 gap-6")

        def render_step_indicator(current: int) -> None:
            steps = ["Select Category", "Request Details", "Review & Submit"]
            with ui.row().classes("items-center gap-3 w-full mb-4"):
                for i, label in enumerate(steps, 1):
                    is_done = i < current
                    is_active = i == current
                    
                    if is_active:
                        circle_cls = "bg-gradient-to-r from-blue-600 to-sky-500 text-white"
                    elif is_done:
                        circle_cls = "bg-gradient-to-r from-emerald-500 to-green-600 text-white"
                    else:
                        circle_cls = "bg-gray-200 text-gray-500"
                    
                    with ui.row().classes("items-center gap-2"):
                        with ui.element("div").classes(
                            f"w-10 h-10 rounded-full flex items-center justify-center text-sm font-bold {circle_cls} transition-all shadow-md"
                        ):
                            if is_done:
                                ui.icon("done", size="20px")
                            else:
                                ui.label(str(i))
                        ui.label(label).classes(
                            f"text-sm {'font-bold text-blue-700' if is_active else ('text-green-700 line-through' if is_done else 'text-gray-500')}"
                        )
                    if i < len(steps):
                        ui.element("div").classes(f"flex-1 h-1 {'bg-gradient-to-r from-green-600 to-emerald-500' if is_done else 'bg-gray-200'} rounded-full transition-all")

        def go_to_step(step: int) -> None:
            state["step"] = step
            step_container.clear()
            with step_container:
                render_current_step()

        def render_step1() -> None:
            render_step_indicator(1)
            ui.label("What type of request would you like to submit?").classes(
                "text-xl sm:text-2xl font-bold text-gray-900 break-words"
            )
            ui.label("Select a category to get started. Choose the one that best matches your needs.").classes("text-sm text-gray-600 font-medium mb-2 break-words")

            with ui.column().classes("gap-3 w-full"):
                for cat_id, cat_label, icon, desc in CATEGORIES:
                    with ui.card().classes(
                        "card-shadow card-hover rounded-2xl p-4 cursor-pointer hover:border-blue-500 "
                        "border-2 border-gray-100 hover:shadow-lg transition-all w-full"
                    ).on("click", lambda c=cat_id: _select_category(c)):
                        with ui.row().classes("items-center gap-3 w-full flex-wrap sm:flex-nowrap"):
                            with ui.element("div").classes(
                                "w-12 h-12 sm:w-14 sm:h-14 rounded-2xl bg-gradient-to-br from-sky-100 to-blue-100 flex items-center justify-center shrink-0"
                            ):
                                ui.icon(icon, size="24px").classes("text-blue-600")
                            with ui.column().classes("gap-1 flex-1 min-w-0"):
                                ui.label(cat_label).classes("font-bold text-gray-900 text-sm sm:text-base break-words")
                                ui.label(desc).classes("text-xs text-gray-600 break-words")
                            ui.icon("arrow_forward", size="20px").classes("text-gray-400 shrink-0 hover:text-blue-600")

        def _select_category(cat_id: str) -> None:
            state["category"] = cat_id
            go_to_step(2)

        def render_step2() -> None:
            render_step_indicator(2)
            cat_label = next(
                (c[1] for c in CATEGORIES if c[0] == state["category"]), "Request"
            )
            ui.label(f"Describe your {cat_label} request").classes(
                "text-xl sm:text-2xl font-bold text-gray-900 break-words"
            )
            ui.label("Fill in the details below. The more information you provide, the faster we can process your request.").classes(
                "text-xs sm:text-sm text-gray-600 font-medium mb-2 break-words"
            )

            with ui.card().classes("card-shadow rounded-2xl p-4 sm:p-8 w-full gap-3 sm:gap-6"):
                # Title
                title_input = ui.input(
                    label="Request Title *",
                    placeholder="e.g. Request VPN access",
                    value=state["title"],
                ).classes("w-full").props("outlined")
                title_input.style("border-radius: 12px !important; border: 2px solid #e5e7eb !important; padding: 10px !important;")

                # Description
                desc_input = ui.textarea(
                    label="Description *",
                    placeholder="Provide details about your request...",
                    value=state["description"],
                ).classes("w-full").props("outlined rows=5")
                desc_input.style("border-radius: 12px !important; border: 2px solid #e5e7eb !important; padding: 10px !important;")

                # Priority
                with ui.row().classes("items-center gap-2 sm:gap-4 w-full flex-wrap sm:flex-nowrap"):
                    ui.label("Priority:").classes("text-xs sm:text-sm font-bold text-gray-700 shrink-0")
                    priority_select = ui.select(
                        options={"low": "Low Priority", "standard": "Standard", "urgent": "⚠️ Urgent"},
                        value=state["priority"],
                        label="Priority",
                    ).classes("flex-1 min-w-[120px] sm:min-w-[160px]").props("outlined dense")

                # AI Triage button
                with ui.row().classes("items-center gap-2 w-full flex-wrap sm:flex-nowrap"):
                    ui.button(
                        "✨ AI Triage",
                        icon="auto_awesome",
                        on_click=lambda: _run_ai_triage(desc_input.value),
                    ).classes(
                        "bg-gradient-to-r from-purple-600 to-indigo-600 text-white rounded-xl px-4 sm:px-5 py-2 text-xs sm:text-sm font-bold hover:shadow-lg shrink-0"
                    ).props("no-caps")
                    ui.label("Let AI analyze").classes(
                        "text-xs text-gray-500 font-medium hidden sm:inline"
                    )

                # Image upload
                ui.label("Attach Files (optional)").classes(
                    "text-xs sm:text-sm font-bold text-gray-700 mt-2"
                )
                ui.upload(
                    label="📸 Click or drag files",
                    multiple=True,
                    auto_upload=True,
                ).classes("w-full").props("accept='.jpg,.jpeg,.png,.pdf,.docx'")

            # Navigation
            with ui.row().classes("justify-between w-full gap-3 sm:gap-4 flex-wrap sm:flex-nowrap"):
                ui.button(
                    "Back",
                    icon="arrow_back",
                    on_click=lambda: go_to_step(1),
                ).props("flat no-caps").classes("text-gray-700 text-xs sm:text-sm font-semibold hover:bg-gray-100 flex-1 min-w-[80px] sm:flex-none")
                ui.button(
                    "Review",
                    icon="arrow_forward",
                    on_click=lambda: _proceed_to_review(
                        title_input.value, desc_input.value, priority_select.value
                    ),
                ).classes(
                    "bg-gradient-to-r from-blue-600 to-sky-500 text-white rounded-xl px-6 sm:px-7 py-2 text-xs sm:text-sm font-bold hover:shadow-lg hover:scale-105 flex-1 min-w-[100px] sm:flex-none"
                ).props("no-caps")

        def _run_ai_triage(description: str) -> None:
            ui.notify("AI is analyzing your request...", type="info", position="top")

        def _proceed_to_review(title: str, desc: str, priority: str) -> None:
            state["title"] = title
            state["description"] = desc
            state["priority"] = priority
            go_to_step(3)

        def render_step3() -> None:
            render_step_indicator(3)
            ui.label("Review your request").classes("text-xl sm:text-2xl font-bold text-gray-900 break-words")
            ui.label("Please confirm the details before submitting. You can edit them once submitted.").classes(
                "text-xs sm:text-sm text-gray-600 font-medium mb-2 break-words"
            )

            cat_label = next(
                (c[1] for c in CATEGORIES if c[0] == state["category"]), "—"
            )

            with ui.card().classes("card-shadow rounded-2xl p-4 sm:p-8 w-full gap-3 sm:gap-4"):
                with ui.column().classes("gap-3 sm:gap-4"):
                    for label, value in [
                        ("Category", cat_label),
                        ("Title", state["title"] or "—"),
                        ("Priority", state["priority"].capitalize()),
                        ("Description", state["description"] or "—"),
                    ]:
                        with ui.column().classes("gap-1"):
                            ui.label(label).classes("text-xs font-bold text-gray-600 uppercase tracking-wide break-words")
                            if label == "Description":
                                ui.label(value).classes("text-xs sm:text-base text-gray-800 bg-gray-50 rounded-xl p-3 break-words")
                            else:
                                ui.label(value).classes("text-base sm:text-lg font-semibold text-gray-900 break-words")
                            ui.separator().classes("mt-2")

            # Navigation
            with ui.row().classes("justify-between w-full gap-3 sm:gap-4 flex-wrap sm:flex-nowrap"):
                ui.button(
                    "Edit",
                    icon="edit",
                    on_click=lambda: go_to_step(2),
                ).props("flat no-caps").classes("text-gray-700 text-xs sm:text-sm font-semibold hover:bg-gray-100 flex-1 min-w-[80px] sm:flex-none")
                ui.button(
                    "Submit",
                    icon="send",
                    on_click=lambda: _submit_request(),
                ).classes(
                    "bg-gradient-to-r from-emerald-500 to-green-600 text-white rounded-xl px-6 sm:px-7 py-2 text-xs sm:text-sm font-bold hover:shadow-lg hover:scale-105 flex-1 min-w-[100px] sm:flex-none"
                ).props("no-caps")

        def _submit_request() -> None:
            ui.notify(
                f"✅ Request submitted successfully! Reference: WA-{state['category'][:3].upper()}-2026",
                type="positive",
                position="top"
            )
            ui.navigate.to("/dashboard")

        def render_current_step() -> None:
            if state["step"] == 1:
                render_step1()
            elif state["step"] == 2:
                render_step2()
            else:
                render_step3()

        with step_container:
            render_current_step()
