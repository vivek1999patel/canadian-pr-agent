import gradio as gr
import requests
import json
from typing import List, Dict, Any, Tuple

# ===== CONFIGURATION =====
BACKEND_URL = "http://localhost:8000"  # Change to your FastAPI server URL
API_ENDPOINT = f"{BACKEND_URL}/api/search-programs"

# Canadian provinces list
CANADIAN_PROVINCES = [
    "Alberta",
    "British Columbia",
    "Manitoba",
    "New Brunswick",
    "Newfoundland and Labrador",
    "Northwest Territories",
    "Nova Scotia",
    "Nunavut",
    "Ontario",
    "Prince Edward Island",
    "Quebec",
    "Saskatchewan",
    "Yukon",
]

EDUCATION_LEVELS = [
    "High School",
    "Diploma",
    "Bachelor",
    "Master",
    "PhD",
]

COUNTRIES = [
    "Canada",
    "United States",
    "United Kingdom",
    "India",
    "China",
    "Australia",
    "Germany",
    "France",
    "Other"
]


# ===== STATE MANAGEMENT =====
class AppState:
    """Manages app state across interactions"""
    def __init__(self):
        self.user_profile = None
        self.matched_programs = []
        self.chat_history = []  # List of (role, message) tuples


# ===== FORM VALIDATION =====
def validate_profile_form(
    country: str,
    province: str,
    has_canadian_education: bool,
    education_level: str,
    total_years_experience: int,
    canadian_years_experience: int,
    occupation: str,
) -> Tuple[bool, str]:
    """
    Validate form inputs.
    Returns: (is_valid, error_message)
    """
    
    # Check required fields
    if not country or country.strip() == "":
        return False, "❌ Current Country is required."
    
    if not education_level or education_level.strip() == "":
        return False, "❌ Education Level is required."
    
    # Check conditional province requirement
    if country.lower().startswith("canada") and (not province or province.strip() == ""):
        return False, "❌ Current Province is required when living in Canada."
    
    # Check work experience logic
    if canadian_years_experience > total_years_experience:
        return False, "❌ Canadian work experience cannot exceed total work experience."
    
    if total_years_experience < 0 or canadian_years_experience < 0:
        return False, "❌ Work experience cannot be negative."
    
    return True, ""


# ===== API COMMUNICATION =====
def call_search_api(profile_dict: Dict[str, Any]) -> Tuple[List[Dict], str]:
    """
    Call FastAPI backend to search for programs.
    Returns: (programs_list, error_message)
    """
    try:
        response = requests.post(
            API_ENDPOINT,
            json={"user_profile": profile_dict},
            timeout=30
        )
        response.raise_for_status()
        
        data = response.json()
        return data.get("matched_programs", []), ""
    
    except requests.exceptions.Timeout:
        return [], "❌ Request timed out. Please try again."
    except requests.exceptions.ConnectionError:
        return [], "❌ Cannot connect to backend. Is the FastAPI server running?"
    except requests.exceptions.HTTPError as e:
        error_detail = e.response.json().get("detail", str(e))
        return [], f"❌ {error_detail}"
    except Exception as e:
        return [], f"❌ Unexpected error: {str(e)}"


# ===== FORMAT PROGRAMS FOR CHAT =====
def format_programs_for_chat(programs: List[Dict]) -> str:
    """
    Format matched programs into a readable markdown message for chat.
    """
    if not programs:
        return "No programs found matching your profile."
    
    message = f"## ✅ Found {len(programs)} Matched Programs\n\n"
    
    for i, program in enumerate(programs, 1):
        name = program.get("program_name", "Unknown")
        jurisdiction = program.get("jurisdiction", "N/A")
        category = program.get("program_category", "N/A")
        difficulty = program.get("difficulty_level", "N/A")
        competition = program.get("competition_level", "N/A")
        certainty = program.get("certainty", 0)
        
        certainty_pct = f"{certainty * 100:.1f}%" if certainty else "N/A"
        
        message += f"### {i}. {name}\n"
        message += f"- **Jurisdiction**: {jurisdiction}\n"
        message += f"- **Category**: {category}\n"
        message += f"- **Difficulty**: {difficulty}\n"
        message += f"- **Competition**: {competition}\n"
        message += f"- **Match Score**: {certainty_pct}\n\n"
    
    message += "---\n\n**You can now ask me questions about these programs, your eligibility, or next steps!**"
    return message


# ===== FORM SUBMISSION HANDLER =====
def on_find_programs_clicked(
    country: str,
    province: str,
    has_canadian_education: bool,
    education_level: str,
    total_years_experience: int,
    canadian_years_experience: int,
    occupation: str,
    state: Dict
) -> Tuple[str, str, List[Tuple], str]:
    """
    Handle "Find Matched Programs" button click.
    
    Returns:
        - error_message: Error to display (empty if success)
        - loading_status: Spinner message
        - chat_display: Chat history to display
        - next_view: Which section to show (determined by conditional)
    """
    
    # Validate form
    is_valid, error_msg = validate_profile_form(
        country, province, has_canadian_education, 
        education_level, total_years_experience, 
        canadian_years_experience, occupation
    )
    
    if not is_valid:
        return error_msg, "", [], "form"  # Stay on form, show error
    
    # Build profile dict
    profile_dict = {
        "current_country": country,
        "current_province": province if country.lower().startswith("canada") else None,
        "has_canadian_education": has_canadian_education,
        "education_level": education_level,
        "total_years_experience": total_years_experience,
        "canadian_years_experience": canadian_years_experience,
        "occupation": occupation if occupation and occupation.strip() else None,
    }
    
    # Call API
    matched_programs, api_error = call_search_api(profile_dict)
    
    if api_error:
        return api_error, "", [], "form"  # Stay on form, show error
    
    # Store in state
    state["user_profile"] = profile_dict
    state["matched_programs"] = matched_programs
    
    # Format programs for chat
    programs_message = format_programs_for_chat(matched_programs)
    
    # Initialize chat history with system message
    state["chat_history"] = [
        ("assistant", programs_message)
    ]
    
    # Return: no error, empty loading, chat history, show chat view
    return "", "", state["chat_history"], "chat"


# ===== GRADIO INTERFACE =====
def create_gradio_app():
    """Create and return Gradio interface"""
    
    # Shared state
    app_state = gr.State({"user_profile": None, "matched_programs": [], "chat_history": []})
    
    with gr.Blocks(title="Canada PR Advisor", theme=gr.themes.Soft(primary_hue="teal")) as demo:
        
        gr.Markdown("# 🍁 Canada PR Advisor")
        gr.Markdown("Find your perfect Canadian PR program path based on your profile.")
        
        # ===== HIDDEN VIEW SELECTOR =====
        current_view = gr.State("form")
        
        # ===== FORM SECTION =====
        with gr.Group(visible=True) as form_section:
            gr.Markdown("## Step 1: Tell Us About Yourself")
            
            with gr.Row():
                current_country = gr.Dropdown(
                    label="Current Country of Residence *",
                    choices=COUNTRIES,
                    value="",
                    interactive=True,
                )
            
            # Conditional province field
            def update_province_visibility(country):
                return gr.update(
                    visible=isinstance(country, str) and country.lower().startswith("canada")
                )
            
            with gr.Row():
                current_province = gr.Dropdown(
                    label="Current Province (Canada only) *",
                    choices=CANADIAN_PROVINCES,
                    value="",
                    interactive=True,
                    visible=False,
                )
            
            current_country.change(
                fn=update_province_visibility,
                inputs=current_country,
                outputs=current_province
            )
            
            with gr.Row():
                has_canadian_education = gr.Checkbox(
                    label="I have completed education in Canada",
                    value=False,
                )
            
            with gr.Row():
                education_level = gr.Dropdown(
                    label="Highest Education Level *",
                    choices=EDUCATION_LEVELS,
                    value="",
                    interactive=True,
                )
            
            with gr.Row():
                total_years_experience = gr.Number(
                    label="Total Years of Work Experience *",
                    value=0,
                    precision=0,
                    minimum=0,
                )
                canadian_years_experience = gr.Number(
                    label="Years of Canadian Work Experience *",
                    value=0,
                    precision=0,
                    minimum=0,
                )
            
            with gr.Row():
                occupation = gr.Textbox(
                    label="Current Occupation (Optional)",
                    placeholder="e.g., Software Engineer, Nurse",
                    interactive=True,
                )
            
            # Error message display
            error_message = gr.Markdown(
                value="",
                visible=False,
                label="Error"
            )
            
            def show_error(error_msg):
                return gr.update(value=error_msg, visible=bool(error_msg))
            
            # Submit button
            find_button = gr.Button(
                "Find Matched Programs",
                variant="primary",
                size="lg",
            )
            
            # Loading message
            loading_message = gr.Markdown(
                value="",
                visible=False,
            )
            
            def show_loading():
                return gr.update(value="⏳ Analyzing your profile to find matched programs...", visible=True)
            
            find_button.click(
                fn=show_loading,
                outputs=loading_message,
            ).then(
                fn=on_find_programs_clicked,
                inputs=[
                    current_country,
                    current_province,
                    has_canadian_education,
                    education_level,
                    total_years_experience,
                    canadian_years_experience,
                    occupation,
                    app_state,
                ],
                outputs=[error_message, loading_message, None, current_view],
            ).then(
                fn=lambda: (gr.update(visible=False), gr.update(visible=True)),
                outputs=[form_section, None],  # Will update chat_section in next step
            )
        
        # ===== CHAT SECTION =====
        with gr.Group(visible=False) as chat_section:
            gr.Markdown("## Step 2: Chat About Your Programs")
            
            chatbot = gr.Chatbot(
                label="Chat Assistant",
                height=400,
                type="tuples",  # (role, message) tuples
            )
            
            with gr.Row():
                user_input = gr.Textbox(
                    label="Ask me anything...",
                    placeholder="e.g., What are my eligibility gaps? How do I apply?",
                    interactive=True,
                    lines=2,
                )
                send_button = gr.Button("Send", variant="primary", size="sm")
            
            with gr.Row():
                back_button = gr.Button("← Back to Edit Profile", variant="secondary")
            
            # Back button handler
            def go_back():
                return (
                    gr.update(visible=True),   # Show form
                    gr.update(visible=False),  # Hide chat
                    "form",                     # Update view state
                    [],                         # Clear chat
                )
            
            back_button.click(
                fn=go_back,
                outputs=[form_section, chat_section, current_view, chatbot],
            )
            
            # Chat send handler (placeholder for now—we'll integrate chat LLM later)
            def on_chat_submit(user_message, chat_history, state):
                """
                Handle chat message.
                For now, just echo back. Later, integrate LLM + RAG.
                """
                if not user_message or user_message.strip() == "":
                    return chat_history, ""
                
                # Add user message to history
                chat_history.append(("user", user_message))
                
                # TODO: Call LLM with context of matched_programs + user_message
                # For now, just placeholder response
                assistant_response = f"Thanks for your question: *{user_message}*\n\nThis is a placeholder. RAG layer coming soon!"
                
                chat_history.append(("assistant", assistant_response))
                
                # Update state
                state["chat_history"] = chat_history
                
                return chat_history, ""
            
            send_button.click(
                fn=on_chat_submit,
                inputs=[user_input, chatbot, app_state],
                outputs=[chatbot, user_input],
            )
            
            # Load initial chat history
            demo.load(
                fn=lambda state: state.get("chat_history", []),
                inputs=app_state,
                outputs=chatbot,
            )
        
        # Update chat_section visibility in the find_button chain
        find_button.click(
            outputs=chat_section,
        ).then(
            fn=lambda: gr.update(visible=True),
            outputs=chat_section,
        )
    
    return demo


# ===== RUN =====
if __name__ == "__main__":
    app = create_gradio_app()
    app.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        debug=True,
    )
