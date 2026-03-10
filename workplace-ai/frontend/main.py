"""
WorkplaceAI NiceGUI frontend entry point.
"""

from __future__ import annotations

import os

from nicegui import app, ui

from pages import admin_dashboard, dashboard, manager_dashboard, submit_request

# ── App-level configuration ───────────────────────────────────────────────────
app.add_static_files("/assets", "assets")

# ── Global CSS with Modern Styling ────────────────────────────────────────
ui.add_head_html("""
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
<style>
  :root {
    --primary-gradient: linear-gradient(135deg, #0ea5e9 0%, #3b82f6 100%);
    --success-gradient: linear-gradient(135deg, #10b981 0%, #34d399 100%);
    --warning-gradient: linear-gradient(135deg, #f59e0b 0%, #fbbf24 100%);
    --danger-gradient: linear-gradient(135deg, #ef4444 0%, #f87171 100%);
  }

  * { 
    font-family: 'Inter', sans-serif;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  }

  html, body { 
    background: linear-gradient(135deg, #f0f4f8 0%, #d9e8f5 100%);
    min-height: 100vh;
    color: #1f2937;
  }

  /* Professional card styling */
  .card-shadow { 
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
    border: 1px solid rgba(255, 255, 255, 0.6);
  }

  .card-hover {
    transition: all 0.3s ease;
  }

  .card-hover:hover {
    box-shadow: 0 20px 40px rgba(0, 0, 0, 0.12);
    transform: translateY(-4px);
  }

  /* Status badges - Modern look */
  .status-pending    { background: linear-gradient(135deg, #fef08a 0%, #fde047 100%); color: #713f12; font-weight: 600; }
  .status-in_review  { background: linear-gradient(135deg, #bfdbfe 0%, #93c5fd 100%); color: #1e3a8a; font-weight: 600; }
  .status-approved   { background: linear-gradient(135deg, #a7f3d0 0%, #6ee7b7 100%); color: #065f46; font-weight: 600; }
  .status-rejected   { background: linear-gradient(135deg, #fecaca 0%, #fca5a5 100%); color: #7c2d12; font-weight: 600; }
  .status-completed  { background: linear-gradient(135deg, #d1d5db 0%, #9ca3af 100%); color: #1f2937; font-weight: 600; }
  .status-cancelled  { background: linear-gradient(135deg, #e5e7eb 0%, #d1d5db 100%); color: #4b5563; font-weight: 600; }

  .priority-urgent   { background: linear-gradient(135deg, #fee2e2 0%, #fecaca 100%); color: #7c2d12; font-weight: 700; }
  .priority-standard { background: linear-gradient(135deg, #dbeafe 0%, #bfdbfe 100%); color: #1e3a8a; font-weight: 600; }
  .priority-low      { background: linear-gradient(135deg, #f3f4f6 0%, #d1d5db 100%); color: #374151; font-weight: 600; }

  /* Badge styles */
  .badge {
    padding: 6px 12px !important;
    border-radius: 9999px !important;
    font-size: 12px !important;
    font-weight: 600 !important;
    display: inline-block;
  }

  /* Animations */
  @keyframes slideInDown {
    from {
      opacity: 0;
      transform: translateY(-20px);
    }
    to {
      opacity: 1;
      transform: translateY(0);
    }
  }

  @keyframes slideInUp {
    from {
      opacity: 0;
      transform: translateY(20px);
    }
    to {
      opacity: 1;
      transform: translateY(0);
    }
  }

  @keyframes fadeIn {
    from { opacity: 0; }
    to { opacity: 1; }
  }

  .animate-slideInDown {
    animation: slideInDown 0.5s ease;
  }

  .animate-slideInUp {
    animation: slideInUp 0.5s ease;
  }

  .animate-fadeIn {
    animation: fadeIn 0.3s ease;
  }

  /* Gradient backgrounds */
  .bg-gradient-primary {
    background: linear-gradient(135deg, #0ea5e9 0%, #3b82f6 100%);
  }

  .bg-gradient-success {
    background: linear-gradient(135deg, #10b981 0%, #34d399 100%);
  }

  .bg-gradient-warning {
    background: linear-gradient(135deg, #f59e0b 0%, #fbbf24 100%);
  }

  .bg-gradient-danger {
    background: linear-gradient(135deg, #ef4444 0%, #f87171 100%);
  }

  /* Icon animations */
  .icon-pulse {
    animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
  }

  @keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.5; }
  }

  /* Professional text styles */
  .text-gradient {
    background: var(--primary-gradient);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
  }

  /* Smooth scrolling */
  html {
    scroll-behavior: smooth;
  }

  /* Input styling */
  input, textarea, select {
    border-radius: 10px !important;
    border: 2px solid #e5e7eb !important;
    transition: all 0.3s ease !important;
  }

  input:focus, textarea:focus, select:focus {
    border-color: #3b82f6 !important;
    box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1) !important;
  }

  /* Button improvements */
  .btn-primary {
    background: var(--primary-gradient) !important;
    color: white !important;
    border: none !important;
    font-weight: 600 !important;
    padding: 10px 20px !important;
    border-radius: 10px !important;
    transition: all 0.3s ease !important;
  }

  .btn-primary:hover {
    box-shadow: 0 10px 25px rgba(59, 130, 246, 0.3) !important;
    transform: translateY(-2px) !important;
  }
</style>
""")

# ── Page routes ───────────────────────────────────────────────────────────────
dashboard.register()
submit_request.register()
manager_dashboard.register()
admin_dashboard.register()

# ── Root redirect ─────────────────────────────────────────────────────────────
@ui.page("/")
def root() -> None:
    ui.navigate.to("/dashboard")


if __name__ in {"__main__", "__mp_main__"}:
    ui.run(
        host=os.getenv("FRONTEND_HOST", "0.0.0.0"),
        port=int(os.getenv("FRONTEND_PORT", "8080")),
        title="WorkplaceAI",
        favicon="🏢",
        dark=False,
        reload=os.getenv("APP_ENV", "development") == "development",
    )
