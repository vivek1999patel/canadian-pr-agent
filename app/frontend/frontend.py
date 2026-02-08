import gradio as gr
import requests
from typing import Dict, Any, List, Tuple


BACKEND_URL = "http://localhost:8000"
SEARCH_ENDPOINT = f"{BACKEND_URL}/api/v1/match-program"
CHAT_ENDPOINT = f"{BACKEND_URL}/api/chat"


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


def call_search_api(profile_dict: Dict[str, Any]) -> Tuple[List[Dict], str, str]:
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
            "",
        )
    except requests.exceptions.Timeout:
        return [], "", "❌ Request timed out. Please try again."
    except requests.exceptions.ConnectionError:
        return [], "", "❌ Cannot connect to backend. Is FastAPI running on 8000?"
    except requests.exceptions.HTTPError as e:
        try:
            detail = e.response.json().get("detail", str(e))
        except Exception:
            detail = str(e)
        return [], "", f"❌ {detail}"
    except Exception as e:
        return [], "", f"❌ Unexpected error: {str(e)}"


def call_chat_api(
    user_message: str,
    profile_dict: Dict[str, Any],
    matched_programs: List[Dict],
) -> Tuple[str, str]:
    try:
        resp = requests.post(
            CHAT_ENDPOINT,
            json={
                "user_message": user_message,
                "user_profile": profile_dict,
                "matched_programs": matched_programs,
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


def create_gradio_app():
    with gr.Blocks(
        title="Canada PR Advisor",
    ) as demo:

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
                label="Current Occupation (Optional)",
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
            gr.Markdown("## Step 2: Chat About Your PR Options")
            chatbot = gr.Chatbot(
                label="PR Advisor Chat",
                height=500,
                show_label=False,
            )

            with gr.Row():
                user_input = gr.Textbox(
                    label="Ask a follow-up question",
                    placeholder="e.g., What are my eligibility gaps?",
                    lines=2,
                )
                send_button = gr.Button("Send", variant="primary")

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
                )

            profile_dict = {
                "current_country": country,
                "current_province": province if country and country.lower().startswith("canada") else None,
                "has_canadian_education": has_can_edu,
                "education_level": edu_level,
                "total_years_experience": total_exp,
                "canadian_years_experience": can_exp,
                "occupation": occ.strip() or None,
            }

            # call backend
            matched_programs, llm_response, api_err = call_search_api(profile_dict)

            if api_err:
                return (
                    gr.update(value=api_err, visible=True),    # error_md
                    gr.update(value="", visible=False),        # loading_md
                    [],                                        # chatbot
                    gr.update(visible=True),                   # form_section
                    gr.update(visible=False),                  # chat_section
                )

            # encode profile + matched_programs in first assistant message metadata
            chat_history = [
                {
                    "role": "assistant",
                    "content": llm_response,
                    # optional: attach metadata if you like
                    "metadata": {
                        "user_profile": profile_dict,
                        "matched_programs": matched_programs,
                    },
                }
            ]

            return (
                gr.update(value="", visible=False),            # error_md
                gr.update(value="", visible=False),            # loading_md
                chat_history,                                  # chatbot
                gr.update(visible=False),                      # form_section
                gr.update(visible=True),                       # chat_section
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
            ],
        )

        def on_chat_submit(user_msg, chat_hist):
            if not user_msg or not user_msg.strip():
                return chat_hist, "", gr.update(value="", visible=False)

            chat_hist = chat_hist or []

            # extract metadata from first assistant message, if present
            user_profile = {}
            matched_programs = []
            if chat_hist:
                first_msg = chat_hist[0]
                meta = (first_msg.get("metadata") or {})
                user_profile = meta.get("user_profile", {})
                matched_programs = meta.get("matched_programs", [])

            # append user message
            chat_hist.append({"role": "user", "content": user_msg})

            assistant_msg, err = call_chat_api(
                user_msg,
                user_profile,
                matched_programs,
            )

            if err:
                return (
                    chat_hist,
                    "",
                    gr.update(value=err, visible=True),
                )

            chat_hist.append({"role": "assistant", "content": assistant_msg})

            # keep metadata on first message
            if chat_hist:
                chat_hist[0]["metadata"] = {
                    "user_profile": user_profile,
                    "matched_programs": matched_programs,
                }

            return (
                chat_hist,
                "",
                gr.update(value="", visible=False),
            )


        send_button.click(
            fn=on_chat_submit,
            inputs=[user_input, chatbot],
            outputs=[chatbot, user_input, chat_error_md],
        )

        def go_back(chat_hist):
            return (
                gr.update(visible=True),
                gr.update(visible=False),
                [],
                gr.update(value="", visible=False),
            )


        back_button.click(
            fn=go_back,
            inputs=[chatbot],
            outputs=[form_section, chat_section, chatbot, chat_error_md],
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
