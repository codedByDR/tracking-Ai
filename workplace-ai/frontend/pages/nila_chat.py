"""
Nila Chatbot Page - Interactive AI Assistant
Integrated into all dashboards
"""

from nicegui import ui
import httpx
import base64
from typing import Optional


class NilaChatbot:
    """Nila chatbot UI component"""
    
    def __init__(self, api_url: str = "http://localhost:8000/api/v1/nila"):
        self.api_url = api_url
        self.conversation = []
    
    async def send_message(self, message: str) -> dict:
        """Send message to Nila and get response"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.api_url}/chat",
                    json={"message": message},
                    timeout=10.0
                )
                if response.status_code == 200:
                    return response.json()
                else:
                    return {
                        "reply": "Sorry, I'm having trouble right now. Please try again.",
                        "intent": "ERROR",
                        "avatar_emotion": "concerned"
                    }
        except Exception as e:
            return {
                "reply": f"Connection error: {str(e)}",
                "intent": "ERROR",
                "avatar_emotion": "concerned"
            }
    
    async def analyze_image(self, image_base64: str) -> dict:
        """Send image to Nila for analysis"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.api_url}/image-analyze",
                    json={"image_base64": image_base64},
                    timeout=30.0
                )
                if response.status_code == 200:
                    return response.json()
                else:
                    return {"status": "error", "message": "Image analysis failed"}
        except Exception as e:
            return {"status": "error", "message": str(e)}


def create_nila_widget(nila: NilaChatbot) -> ui.dialog:
    """Create Nila chatbot dialog widget"""
    
    nila_dialog = ui.dialog()
    
    with nila_dialog, ui.card().classes('w-full max-w-md'):
        # Header
        with ui.row().classes('w-full items-center justify-between'):
            ui.label('Nila - Your Assistant ✨').classes('text-lg font-bold')
            ui.button('✕', on_click=nila_dialog.close).props('flat')
        
        # Chat display area
        chat_display = ui.column().classes('w-full h-80 overflow-y-auto border rounded p-3 bg-white')
        
        # Chat input and buttons
        with ui.row().classes('w-full gap-2'):
            message_input = ui.input('Message Nila...').props('outlined').classes('flex-grow')
            
            async def send_text():
                if not message_input.value:
                    return
                
                user_msg = message_input.value
                message_input.value = ''
                
                # Add user message to display
                with chat_display:
                    ui.label(f"You: {user_msg}").classes('text-right text-blue-600 text-sm')
                
                # Get Nila response
                response = await nila.send_message(user_msg)
                nila_msg = response.get('reply', 'I could not understand that.')
                
                # Add Nila response
                with chat_display:
                    ui.label(f"Nila: {nila_msg}").classes('text-left text-pink-600 text-sm font-medium')
            
            send_button = ui.button('📤', on_click=send_text).props('outline')
        
        # Quick actions
        with ui.row().classes('w-full gap-2 flex-wrap'):
            async def ask_create():
                message_input.value = "How do I create a request?"
                await send_text()
            
            async def ask_track():
                message_input.value = "Where is my request?"
                await send_text()
            
            async def ask_help():
                message_input.value = "Can you help me?"
                await send_text()
            
            ui.button('📝 Create', on_click=ask_create).props('outline').classes('text-xs')
            ui.button('📊 Track', on_click=ask_track).props('outline').classes('text-xs')
            ui.button('❓ Help', on_click=ask_help).props('outline').classes('text-xs')
        
        # Divider
        ui.separator()
        
        # Image upload section
        ui.label('Or upload a photo:').classes('text-sm font-semibold')
        
        async def handle_upload(e):
            """Handle image upload"""
            if e.content:
                # Read file and encode to base64
                file_data = e.content.read()
                image_base64 = base64.b64encode(file_data).decode()
                
                # Send to Nila
                result = await nila.analyze_image(image_base64)
                
                if result.get('status') == 'success':
                    # Add response
                    with chat_display:
                        ui.label(f"Nila: {result.get('nila_response')}").classes('text-left text-pink-600 text-sm font-medium')
                    
                    # Show form pre-fill suggestion
                    ui.notify(f"Form prefilled! Type: {result['analysis']['request_type']}")
        
        ui.upload(label='📸 Photo', on_upload=handle_upload).props('accept=image/*')
    
    return nila_dialog


def create_floating_nila_button(nila: NilaChatbot) -> None:
    """Create floating Nila button in footer"""
    
    nila_dialog = create_nila_widget(nila)
    
    with ui.footer().classes('bg-white border-t').props('flat'):
        with ui.row().classes('w-full justify-between items-center px-4'):
            ui.label("💡 Tip: Click Nila to ask questions anytime").classes('text-sm text-gray-600')
            
            def open_nila():
                nila_dialog.open()
            
            ui.button('🤖 Nila', on_click=open_nila).props('outline').classes('text-pink-600')


# Create page route
nila_chatbot = NilaChatbot()


@ui.page('/nila')
async def nila_page():
    """Dedicated Nila chatbot page"""
    
    with ui.card().classes('w-full max-w-2xl mx-auto'):
        ui.label('Nila - Your Workplace Assistant ✨').classes('text-2xl font-bold')
        ui.label('Text, voice commands, and image recognition').classes('text-gray-600')
        
        # Chat area
        chat_display = ui.column().classes('w-full h-96 border rounded p-4 bg-gray-50 overflow-y-auto')
        
        # Example conversation starter
        with chat_display:
            ui.label("Nila: Hi! 👋 How can I help you today?").classes('text-left text-pink-600 font-medium')
        
        # Input area
        with ui.row().classes('w-full gap-2'):
            message_input = ui.input('Ask Nila...').props('outlined').classes('flex-grow')
            
            async def send_message():
                if not message_input.value:
                    return
                
                msg = message_input.value
                message_input.value = ''
                
                # Display user message
                with chat_display:
                    ui.label(f"You: {msg}").classes('text-right text-blue-600')
                
                # Get response
                response = await nila_chatbot.send_message(msg)
                nila_msg = response.get('reply', 'I could not process that.')
                
                # Display Nila response
                with chat_display:
                    ui.label(f"Nila: {nila_msg}").classes('text-left text-pink-600 font-medium')
            
            ui.button('Send', on_click=send_message)
        
        # Quick actions
        ui.label('Quick Actions:').classes('font-semibold mt-4')
        with ui.row().classes('gap-2 flex-wrap'):
            async def quick_action(text: str):
                message_input.value = text
                await send_message()
            
            ui.button('📝 Create Request', on_click=lambda: quick_action("I want to create a new request")).props('outline')
            ui.button('📊 Check Status', on_click=lambda: quick_action("Where is my request?")).props('outline')
            ui.button('❓ Get Help', on_click=lambda: quick_action("Can you help me?")).props('outline')
            ui.button('🎤 Voice Mode', on_click=lambda: ui.notify("Voice mode (demo)")).props('outline')
