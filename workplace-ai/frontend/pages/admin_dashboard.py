"""
Admin Analytics Dashboard page.
Shows KPIs, charts, SLA compliance, and report export.
"""

from __future__ import annotations

from nicegui import ui

from components.navbar import render_navbar


def register() -> None:
    @ui.page("/admin")
    def admin_page() -> None:
        render_navbar("admin")

        with ui.column().classes("w-full max-w-7xl mx-auto px-4 sm:px-6 py-6 gap-6"):

            # ── Header ─────────────────────────────────────────────────────────
            with ui.column().classes("gap-4 w-full"):
                with ui.column().classes("gap-2"):
                    ui.label("Admin Analytics Dashboard").classes("text-2xl sm:text-3xl font-bold text-gray-900 break-words")
                    ui.label("System-wide request metrics, performance tracking, and SLA compliance monitoring").classes(
                        "text-sm sm:text-base text-gray-600 font-medium break-words"
                    )
                # Date range filter
                with ui.row().classes("items-center gap-2 flex-wrap"):
                    ui.input(label="From").props("outlined dense type=date").classes("w-32")
                    ui.input(label="To").props("outlined dense type=date").classes("w-32")
                    ui.button(
                        "📊 Export",
                        icon="download",
                        on_click=lambda: _export_dialog(),
                    ).classes(
                        "bg-gradient-to-r from-sky-500 to-blue-600 text-white rounded-xl px-4 sm:px-5 py-2 text-sm font-bold hover:shadow-lg whitespace-nowrap"
                    ).props("no-caps")

            # ── KPI cards with proper spacing ──────────────────────────────────────────────
            with ui.row().classes("w-full gap-3 sm:gap-4 flex-wrap"):
                kpis = [
                    ("Total Requests", "1,284", "This month", "blue", "list_alt"),
                    ("Avg Resolution", "18.4h", "vs 24h SLA", "green", "timer"),
                    ("SLA Compliance", "94.2%", "+2.1% vs last", "emerald", "check_circle_outline"),
                    ("Open Requests", "47", "All categories", "yellow", "pending_actions"),
                    ("Escalated", "3", "Need attention", "red", "warning_amber"),
                ]
                
                for label, value, sub, color, icon in kpis:
                    color_map = {
                        "blue": ("from-sky-50 to-blue-50", "border-blue-500", "text-blue-600"),
                        "green": ("from-emerald-50 to-green-50", "border-green-500", "text-green-600"),
                        "emerald": ("from-teal-50 to-emerald-50", "border-teal-500", "text-emerald-600"),
                        "yellow": ("from-amber-50 to-yellow-50", "border-yellow-500", "text-yellow-600"),
                        "red": ("from-rose-50 to-red-50", "border-red-500", "text-red-600"),
                    }
                    bg_gradient, border, text_color = color_map.get(color, ("from-gray-50 to-slate-50", "border-gray-500", "text-gray-600"))
                    
                    with ui.card().classes(
                        f"card-shadow card-hover rounded-2xl p-4 flex-1 min-w-[130px] bg-gradient-to-br {bg_gradient} border-t-4 {border} transition-all"
                    ):
                        with ui.column().classes("gap-2"):
                            ui.label(label).classes("text-xs text-gray-600 font-bold uppercase tracking-tight whitespace-nowrap")
                            ui.label(value).classes("text-2xl sm:text-3xl font-bold text-gray-900 break-words")
                            ui.label(sub).classes("text-xs text-gray-500 font-medium break-words")
                            ui.icon(icon, size="32px").classes(f"{text_color} opacity-60")

            # ── Charts row with professional styling ────────────────────────────────────
            with ui.row().classes("w-full gap-6"):
                # Requests by category
                with ui.card().classes("card-shadow rounded-2xl p-6 flex-1"):
                    ui.label("Requests by Category").classes(
                        "text-lg font-bold text-gray-900 mb-5 block"
                    )
                    categories = [
                        ("System Access", 312, "sky"),
                        ("Hardware", 287, "blue"),
                        ("Facilities", 241, "indigo"),
                        ("General Services", 198, "purple"),
                        ("Visitor Access", 246, "cyan"),
                    ]
                    for cat, count, color in categories:
                        total = 1284
                        pct = round(count / total * 100)
                        with ui.column().classes("gap-2 mb-4"):
                            with ui.row().classes("items-center justify-between"):
                                ui.label(cat).classes("text-sm font-semibold text-gray-700")
                                with ui.row().classes("items-center gap-2"):
                                    ui.label(f"{count}").classes("text-sm font-bold text-gray-800")
                                    ui.label(f"({pct}%)").classes("text-xs text-gray-500")
                            with ui.element("div").classes(f"w-full bg-gray-100 rounded-full h-3 overflow-hidden"):
                                color_map = {"sky": "from-sky-400 to-blue-500", "blue": "from-blue-400 to-blue-600", "indigo": "from-indigo-400 to-indigo-600", "purple": "from-purple-400 to-purple-600", "cyan": "from-cyan-400 to-teal-500"}
                                ui.element("div").classes(
                                    f"bg-gradient-to-r {color_map[color]} h-3 rounded-full transition-all"
                                ).style(f"width: {pct}%")

                # SLA compliance by department
                with ui.card().classes("card-shadow rounded-2xl p-6 flex-1"):
                    ui.label("SLA Compliance by Department").classes(
                        "text-lg font-bold text-gray-900 mb-5 block"
                    )
                    departments = [
                        ("Engineering", 97, "green"),
                        ("Sales", 91, "green"),
                        ("HR", 95, "green"),
                        ("Finance", 88, "yellow"),
                        ("Operations", 82, "orange"),
                    ]
                    for dept, pct, color in departments:
                        color_map = {
                            "green": "from-emerald-400 to-green-500",
                            "yellow": "from-yellow-400 to-amber-500",
                            "orange": "from-orange-400 to-red-500"
                        }
                        with ui.column().classes("gap-2 mb-4"):
                            with ui.row().classes("items-center justify-between"):
                                ui.label(dept).classes("text-sm font-semibold text-gray-700")
                                ui.label(f"{pct}%").classes("text-sm font-bold text-gray-800")
                            with ui.element("div").classes("w-full bg-gray-100 rounded-full h-3 overflow-hidden"):
                                ui.element("div").classes(
                                    f"bg-gradient-to-r {color_map[color]} h-3 rounded-full transition-all"
                                ).style(f"width: {pct}%")

            # ── Recent activity table ──────────────────────────────────────────
            with ui.card().classes("card-shadow rounded-2xl p-6 w-full"):
                with ui.row().classes("items-center justify-between mb-5"):
                    ui.label("Recent Requests").classes("text-lg font-bold text-gray-900")
                    ui.button("View All", icon="arrow_forward", on_click=lambda: None).props(
                        "flat no-caps"
                    ).classes("text-blue-600 text-sm font-semibold hover:bg-blue-50")

                columns = [
                    {"name": "ref", "label": "Reference", "field": "ref", "align": "left"},
                    {"name": "title", "label": "Title", "field": "title", "align": "left"},
                    {"name": "requester", "label": "Requester", "field": "requester", "align": "left"},
                    {"name": "category", "label": "Category", "field": "category", "align": "left"},
                    {"name": "status", "label": "Status", "field": "status", "align": "left"},
                    {"name": "created", "label": "Submitted", "field": "created", "align": "left"},
                ]
                rows = [
                    {"ref": "WA-20260309-2187", "title": "New Laptop", "requester": "Sarah Johnson",
                     "category": "Hardware", "status": "In Review", "created": "2026-03-08"},
                    {"ref": "WA-20260309-5512", "title": "Salesforce Access", "requester": "Michael Chen",
                     "category": "System Access", "status": "Pending", "created": "2026-03-09"},
                    {"ref": "WA-20260309-1042", "title": "VPN Access", "requester": "Alex Kim",
                     "category": "System Access", "status": "Approved", "created": "2026-03-07"},
                ]
                ui.table(columns=columns, rows=rows, row_key="ref").classes("w-full text-sm")

        def _export_dialog() -> None:
            with ui.dialog() as dialog, ui.card().classes("p-8 w-96 gap-4 rounded-2xl"):
                ui.label("Export Report").classes("text-lg font-bold text-gray-900")
                fmt = ui.select(
                    options={"csv": "CSV", "pdf": "PDF"},
                    value="csv",
                    label="Format",
                ).classes("w-full").props("outlined")
                ui.select(
                    options=["All Departments", "Engineering", "Sales", "HR", "Finance"],
                    value="All Departments",
                    label="Department",
                ).classes("w-full").props("outlined")
                with ui.row().classes("justify-end gap-3 mt-4"):
                    ui.button("Cancel", on_click=dialog.close).props("flat no-caps").classes("text-gray-700 hover:bg-gray-100")
                    ui.button(
                        "Download",
                        icon="download",
                        on_click=lambda: (
                            dialog.close(),
                            ui.notify("📊 Report download started", type="positive", position="top"),
                        ),
                    ).classes("bg-gradient-to-r from-blue-600 to-sky-500 text-white rounded-xl px-5 py-2 text-sm font-bold hover:shadow-lg").props("no-caps")
            dialog.open()

