"""Top navigation bar component with modern professional design."""

from __future__ import annotations

from nicegui import ui


def render_navbar(current_page: str = "dashboard") -> None:
    """Render the top navigation bar with professional styling."""
    nav_items = [
        {"label": "Dashboard", "icon": "dashboard", "path": "/dashboard"},
        {"label": "New Request", "icon": "add_circle_outline", "path": "/submit"},
        {"label": "Manager", "icon": "approval", "path": "/manager"},
        {"label": "Admin", "icon": "admin_panel_settings", "path": "/admin"},
    ]

    with ui.header(elevated=True).classes(
        "bg-white border-b-2 border-slate-100 px-4 py-3 flex items-center justify-between flex-wrap"
    ).style("box-shadow: 0 10px 30px rgba(0, 0, 0, 0.08)"):
        
        # Logo + brand
        with ui.row().classes("items-center gap-2 shrink-0").on("click", lambda: ui.navigate.to("/dashboard")):
            with ui.element("div").classes("w-9 h-9 rounded-lg bg-gradient-to-br from-sky-500 to-blue-600 flex items-center justify-center"):
                ui.icon("business_center", size="20px").classes("text-white")
            ui.label("WorkplaceAI").classes("text-base font-bold text-gray-900 hidden sm:block")

        # Navigation links - Horizontal
        with ui.row().classes("items-center gap-0 flex-1 justify-center"):
            for item in nav_items:
                is_active = item["path"] == f"/{current_page}" or (current_page == "manager" and item["path"] == "/manager") or (current_page == "admin" and item["path"] == "/admin")
                
                if is_active:
                    btn_classes = "text-blue-600 bg-blue-50 border-b-2 border-blue-600 font-semibold"
                else:
                    btn_classes = "text-gray-600 hover:text-blue-600 hover:bg-blue-50 border-b-2 border-transparent"
                
                ui.button(
                    item["label"],
                    icon=item["icon"],
                    on_click=lambda p=item["path"]: ui.navigate.to(p),
                ).classes(f"rounded-none px-3 py-3 text-xs sm:text-sm font-medium {btn_classes} whitespace-nowrap").props("flat no-caps")

        # Right side: notifications + settings + user profile
        with ui.row().classes("items-center gap-2 shrink-0"):
            # Notification button with badge
            with ui.button(icon="notifications_outlined").props("flat round dense").classes("text-gray-600 hover:text-blue-600 hover:bg-gray-100"):
                with ui.badge("3").classes("bg-red-500 text-white text-xs font-bold"):
                    pass
            
            # User profile avatar
            with ui.avatar(color="sky-500", text_color="white", size="32px"):
                ui.label("AR").classes("text-xs font-bold")
