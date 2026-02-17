import gradio as gr
import requests
from typing import Dict, Any, List, Tuple


BACKEND_URL = "http://localhost:8000"
SEARCH_ENDPOINT = f"{BACKEND_URL}/api/v1/match-program"
CHAT_ENDPOINT = f"{BACKEND_URL}/api/v1/chat"

CANADIAN_PROVINCES = [
    "Alberta", "British Columbia", "Manitoba", "New Brunswick",
    "Newfoundland and Labrador", "Northwest Territories", "Nova Scotia",
    "Nunavut", "Ontario", "Prince Edward Island", "Quebec",
    "Saskatchewan", "Yukon",
]
EDUCATION_LEVELS = ["High School", "Diploma", "Bachelor", "Master", "PhD"]
COUNTRIES = [
    "Canada", "United States", "United Kingdom", "India", "China",
    "Australia", "Germany", "France", "Other",
]


def validate_profile_form(
    country: str,
    province: str,
    has_canadian_education: bool,
    education_level: str,
    total_years_experience: int,
    canadian_years_experience: int,
    occupation: str,
) -> Tuple[bool, str]:
    if not country or country.strip() == "":
        return False, "❌ Current Country is required."
    if not education_level or education_level.strip() == "":
        return False, "❌ Education Level is required."
    if country.lower().startswith("canada") and (not province or province.strip() == ""):
        return False, "❌ Current Province is required when living in Canada."
    if canadian_years_experience > total_years_experience:
        return False, "❌ Canadian work experience cannot exceed total work experience."
    if total_years_experience < 0 or canadian_years_experience < 0:
        return False, "❌ Work experience cannot be negative."
    return True, ""


def call_search_api(profile_dict: Dict[str, Any]) -> Tuple[List[Dict], str, str, str]:
    try:
        resp = requests.post(
            SEARCH_ENDPOINT,
            json=profile_dict,
            timeout=60,
        )
        resp.raise_for_status()
        data = resp.json()
        return (
            data.get("matched_programs", []),
            data.get("llm_response", ""),
            data.get("session_id", ""),
            "",
        )
    except requests.exceptions.Timeout:
        return [], "", "", "❌ Request timed out. Please try again."
    except requests.exceptions.ConnectionError:
        return [], "", "", "❌ Cannot connect to backend. Is FastAPI running on 8000?"
    except requests.exceptions.HTTPError as e:
        try:
            detail = e.response.json().get("detail", str(e))
        except Exception:
            detail = str(e)
        return [], "", "", f"❌ {detail}"
    except Exception as e:
        return [], "", "", f"❌ Unexpected error: {str(e)}"


def call_chat_api(
    user_message: str,
    session_id: str,
) -> Tuple[str, str]:
    try:
        print(f"session_id {session_id} in call_chat_api() in frontend.py")
        resp = requests.post(
            CHAT_ENDPOINT,
            json={
                "session_id": session_id,
                "user_message": user_message,
            },
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()
        return data.get("assistant_response", ""), ""
    except requests.exceptions.Timeout:
        return "", "❌ Chat request timed out. Please try again."
    except requests.exceptions.ConnectionError:
        return "", "❌ Cannot connect to backend."
    except requests.exceptions.HTTPError as e:
        try:
            detail = e.response.json().get("detail", str(e))
        except Exception:
            detail = str(e)
        return "", f"❌ {detail}"
    except Exception as e:
        return "", f"❌ Error: {str(e)}"


def toggle_send_button(text: str):
    text = (text or "").strip()
    return gr.Button(interactive=bool(text))


def create_gradio_app():

    with gr.Blocks(
        title="Canada PR Advisor",
        fill_height=True,
        css="""
        .gradio-container {height: 100vh !important;}

        /* Make the chatbot itself fill available vertical space */
        #chatbot {height: calc(100vh - 350px) !important;}

        /* Remove internal max-height on the scroll area */
        #chatbot .wrap > div:nth-child(2) {
            height: 100% !important;
            max-height: none !important;
        }

        /* Single combined control */
        #chat_row {
            display: flex !important;
            align-items: center !important;
            gap: 0 !important;

            background-color: var(--block-background-fill) !important;
            border-radius: 8px !important;
            border: 1px solid var(--border-color-primary) !important;
            overflow: hidden !important;

            padding-left: 18px !important;
            padding-right: 0 !important;
        }

        /* Textbox wrapper should take remaining space */
        #chat_input {
            flex: 1 1 auto !important;
        }

        /* Textbox: borderless & full-height */
        #chat_input textarea {
            border: none !important;
            box-shadow: none !important;
            background: transparent !important;
            padding-left: 0 !important;
            resize: none !important;
            overflow-y: hidden !important;
            height: 38px !important;
        }

        /* Wrapper for send button */
        #send_btn {
            flex: 0 0 24px !important;
            width: 24px !important;
            min-width: 24px !important;
            height: 100% !important;
        }

        /* Actual send button icon */
        #send_btn button {
            width: 100% !important;
            height: 100% !important;

            padding: 0 4px !important;
            border: none !important;
            border-radius: 0 !important;
            background: transparent !important;

            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
            font-size: 14px !important;
            color: var(--body-text-color) !important;
        }

        /* Disabled state: subtle */
        #send_btn button[disabled] {
            opacity: 0.35 !important;
        }

        /* Margin around Step 2 heading */
        #chat_heading {
            margin-top: 16px !important;
            margin-bottom: 12px !important;
            margin-left: 8px !important;
        }

        /* Header row for title + End button */
        #chat_header_row {
            display: flex !important;
            align-items: center !important;
        }

        /* Push End button to the right */
        #chat_header_row > .wrap:last-child,
        #chat_header_row > div:last-child {
            margin-left: auto !important;
        }

        /* Compact End button styling */
        #end_chat_btn {
            flex: 0 0 auto !important;
        }

        #end_chat_btn button {
            min-width: 48px !important;
            padding: 4px 12px !important;
            height: 32px !important;
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
            font-size: 12px !important;
        }
        """,
    ) as demo:
        session_state = gr.State("")

        gr.Markdown("# 🍁 Canada PR Advisor")
        gr.Markdown("Find your top Canadian PR pathways based on your profile.")

        with gr.Group(visible=True) as form_section:
            gr.Markdown("## Step 1: Tell Us About Yourself")

            current_country = gr.Dropdown(
                label="Current Country of Residence *",
                choices=COUNTRIES,
                value=None,
                interactive=True,
            )

            def update_province_visibility(country):
                show = isinstance(country, str) and country.lower().startswith("canada")
                return gr.update(visible=show, value=None)

            current_province = gr.Dropdown(
                label="Current Province (Canada only) *",
                choices=CANADIAN_PROVINCES,
                value=None,
                visible=False,
                interactive=True,
            )
            current_country.change(
                fn=update_province_visibility,
                inputs=current_country,
                outputs=current_province,
            )

            has_canadian_education = gr.Checkbox(
                label="I have completed education in Canada",
                value=False,
            )

            education_level = gr.Dropdown(
                label="Highest Education Level *",
                choices=EDUCATION_LEVELS,
                value=None,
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

            occupation = gr.Textbox(
                label="Current Occupation *",
                placeholder="e.g., Software Engineer, Nurse",
                interactive=True,
            )

            error_md = gr.Markdown(value="", visible=False)
            loading_md = gr.Markdown(value="", visible=False)

            find_button = gr.Button(
                "Find Matched Programs",
                variant="primary",
                size="lg",
            )

        with gr.Group(visible=False) as chat_section:
            with gr.Row(elem_id="chat_header_row"):
                gr.Markdown(
                    "## Chat About Your PR Options",
                    elem_id="chat_heading",
                )
                end_chat_button = gr.Button(
                    "End",
                    variant="secondary",
                    scale=0,
                    elem_id="end_chat_btn",
                )

            chatbot = gr.Chatbot(
                label="PR Advisor Chat",
                show_label=False,
                elem_id="chatbot",
            )

            with gr.Row(elem_id="chat_row"):
                user_input = gr.Textbox(
                    placeholder="Ask a follow-up",
                    show_label=False,
                    lines=1,
                    scale=9,
                    elem_id="chat_input",
                )
                send_button = gr.Button(
                    value="➤",
                    variant="secondary",
                    interactive=False,
                    elem_id="send_btn",
                )

            chat_error_md = gr.Markdown(value="", visible=False)
            back_button = gr.Button("← Back to Edit Profile", variant="secondary")

        # ---------- Handlers ----------

        def on_find_programs_clicked(
            country,
            province,
            has_can_edu,
            edu_level,
            total_exp,
            can_exp,
            occ,
        ):
            total_exp = int(total_exp or 0)
            can_exp = int(can_exp or 0)

            ok, err = validate_profile_form(
                country, province, has_can_edu,
                edu_level, total_exp, can_exp, occ,
            )
            if not ok:
                return (
                    gr.update(value=err, visible=True),        # error_md
                    gr.update(value="", visible=False),        # loading_md
                    [],                                        # chatbot
                    gr.update(visible=True),                   # form_section
                    gr.update(visible=False),                  # chat_section
                    "",
                )

            profile_dict = {
                "current_country": country,
                "current_province": (
                    province if country and country.lower().startswith("canada") else None
                ),
                "has_canadian_education": has_can_edu,
                "education_level": edu_level,
                "total_years_experience": total_exp,
                "canadian_years_experience": can_exp,
                "occupation": occ.strip() or None,
            }

            matched_programs, llm_response, session_id, api_err = call_search_api(profile_dict)

            if api_err:
                return (
                    gr.update(value=api_err, visible=True),    # error_md
                    gr.update(value="", visible=False),        # loading_md
                    [],                                        # chatbot
                    gr.update(visible=True),                   # form_section
                    gr.update(visible=False),                  # chat_section
                    "",
                )

            print(f"session_id {session_id} in on_find_programs_clicked()")
            chat_history = [
                {"role": "assistant", "content": llm_response}
            ]

            print(f"chat_history {chat_history} in on_find_programs_clicked()")
            return (
                gr.update(value="", visible=False),            # error_md
                gr.update(value="", visible=False),            # loading_md
                chat_history,                                  # chatbot
                gr.update(visible=False),                      # form_section
                gr.update(visible=True),                       # chat_section
                session_id,                                    # session_state
            )

        find_button.click(
            fn=on_find_programs_clicked,
            inputs=[
                current_country,
                current_province,
                has_canadian_education,
                education_level,
                total_years_experience,
                canadian_years_experience,
                occupation,
            ],
            outputs=[
                error_md,
                loading_md,
                chatbot,
                form_section,
                chat_section,
                session_state,
            ],
        )

        def on_chat_submit(user_msg, chat_hist, session_id):
            if not user_msg or not user_msg.strip():
                return chat_hist, "", gr.update(value="", visible=False)

            chat_hist = chat_hist or []
            print(f"chat_history {chat_hist} in on_chat_submit()")

            chat_hist.append({"role": "user", "content": user_msg})

            print(f"session_id {session_id} in on_chat_submit()")
            assistant_msg, err = call_chat_api(
                user_msg,
                session_id,
            )

            if err:
                return (
                    chat_hist,
                    "",
                    gr.update(value=err, visible=True),
                )

            chat_hist.append({"role": "assistant", "content": assistant_msg})

            return (
                chat_hist,
                "",
                gr.update(value="", visible=False),
            )

        user_input.input(
            fn=toggle_send_button,
            inputs=user_input,
            outputs=send_button,
        )

        send_button.click(
            fn=on_chat_submit,
            inputs=[user_input, chatbot, session_state],
            outputs=[chatbot, user_input, chat_error_md],
        )

        def go_back(chat_hist):
            return (
                gr.update(visible=True),            # form_section
                gr.update(visible=False),           # chat_section
                [],                                 # chatbot
                gr.update(value="", visible=False), # chat_error_md
                "",                                 # session_state
            )

        back_button.click(
            fn=go_back,
            inputs=[chatbot],
            outputs=[form_section, chat_section, chatbot, chat_error_md, session_state],
        )

        # End button uses same behavior as back_button
        end_chat_button.click(
            fn=go_back,
            inputs=[chatbot],
            outputs=[form_section, chat_section, chatbot, chat_error_md, session_state],
        )

    return demo


if __name__ == "__main__":
    app = create_gradio_app()
    app.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=True,
        debug=True,
        theme=gr.themes.Soft(primary_hue="teal"),
    )
