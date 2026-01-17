import gradio as gr


def collect_profile(
    age,
    country_residence,
    marital_status,
    spouse_accompanying,
    highest_education,
    has_eca,
    total_experience_years,
    canadian_experience_years,
    primary_occupation,
    language,
    test_type,
    clb_level,
    target_province,
    has_job_offer,
    has_canadian_study,
    has_relatives_in_canada,
):
    # For now, just echo the collected data; you can later send this to your backend.
    profile = {
        "age": age,
        "country_residence": country_residence,
        "marital_status": marital_status,
        "spouse_accompanying": spouse_accompanying,
        "highest_education": highest_education,
        "has_eca": has_eca,
        "total_experience_years": total_experience_years,
        "canadian_experience_years": canadian_experience_years,
        "primary_occupation": primary_occupation,
        "language": language,
        "test_type": test_type,
        "clb_level": clb_level,
        "target_province": target_province,
        "has_job_offer": has_job_offer,
        "has_canadian_study": has_canadian_study,
        "has_relatives_in_canada": has_relatives_in_canada,
    }
    return profile

# defaults in one place so clear() can reuse them
DEFAULTS = {
    "age": 28,
    "country_residence": "",
    "marital_status": "Single",
    "spouse_accompanying": False,
    "highest_education": None,
    "has_eca": "No",
    "total_experience_years": 3,
    "canadian_experience_years": 0,
    "primary_occupation": "",
    "language": "English",
    "test_type": "IELTS",
    "clb_level": 8,
    "target_province": "Any",
    "has_job_offer": False,
    "has_canadian_study": False,
    "has_relatives_in_canada": False,
}


def clear_form():
    return (
        DEFAULTS["age"],
        DEFAULTS["country_residence"],
        DEFAULTS["marital_status"],
        DEFAULTS["spouse_accompanying"],
        DEFAULTS["highest_education"],
        DEFAULTS["has_eca"],
        DEFAULTS["total_experience_years"],
        DEFAULTS["canadian_experience_years"],
        DEFAULTS["primary_occupation"],
        DEFAULTS["language"],
        DEFAULTS["test_type"],
        DEFAULTS["clb_level"],
        DEFAULTS["target_province"],
        DEFAULTS["has_job_offer"],
        DEFAULTS["has_canadian_study"],
        DEFAULTS["has_relatives_in_canada"],
        None,  # clear JSON output
    )

with gr.Blocks(
    theme=gr.themes.Default(neutral_hue="slate", primary_hue="blue"),
    css="""
    body { background-color: #fafafa; }
    .gradio-container { max-width: 900px; margin: 0 auto; }
    """,
) as demo:
    gr.Markdown(
        "## PR Profile\n"
        "Provide a few details about your background so the PR agent can find matching Canadian PR programs."
    )

    with gr.Row():
        with gr.Column():
            age = gr.Slider(
                minimum=18,
                maximum=60,
                value=28,
                step=1,
                label="Age",
            )
            country_residence = gr.Textbox(
                label="Current country of residence",
                placeholder="e.g., Canada, India",
            )
            marital_status = gr.Dropdown(
                ["Single", "Married", "Common-law", "Separated", "Divorced"],
                value="Single",
                label="Marital status",
            )
            spouse_accompanying = gr.Checkbox(
                label="Spouse/partner will accompany",
                value=False,
            )

        with gr.Column():
            highest_education = gr.Dropdown(
                [
                    "High school",
                    "1-year post-secondary",
                    "2-year post-secondary",
                    "Bachelor's degree",
                    "Master's degree",
                    "PhD",
                ],
                label="Highest completed education",
            )
            has_eca = gr.Radio(
                ["Yes", "No"],
                value="No",
                label="ECA for foreign education completed?",
            )
            total_experience_years = gr.Slider(
                minimum=0,
                maximum=20,
                value=3,
                step=1,
                label="Total years of skilled work experience",
            )
            canadian_experience_years = gr.Slider(
                minimum=0,
                maximum=20,
                value=0,
                step=1,
                label="Years of Canadian work experience",
            )

    with gr.Row():
        with gr.Column():
            primary_occupation = gr.Textbox(
                label="Primary occupation",
                placeholder="e.g., Software Engineer (NOC 21232)",
            )
            language = gr.Dropdown(
                ["English", "French"],
                value="English",
                label="First official language",
            )
            test_type = gr.Dropdown(
                ["IELTS", "CELPIP", "TEF", "TCF", "Not taken yet"],
                value="IELTS",
                label="Language test type",
            )
            clb_level = gr.Slider(
                minimum=0,
                maximum=12,
                value=8,
                step=1,
                label="Approximate CLB level",
            )

        with gr.Column():
            target_province = gr.Dropdown(
                [
                    "Any",
                    "Ontario",
                    "British Columbia",
                    "Alberta",
                    "Manitoba",
                    "Saskatchewan",
                    "Nova Scotia",
                    "New Brunswick",
                    "Prince Edward Island",
                    "Newfoundland and Labrador",
                    "Quebec",
                    "Yukon",
                    "Northwest Territories",
                    "Nunavut",
                ],
                value="Any",
                label="Target province/territory",
            )
            has_job_offer = gr.Checkbox(
                label="I have a valid job offer in Canada",
                value=False,
            )
            has_canadian_study = gr.Checkbox(
                label="I have completed studies in Canada",
                value=False,
            )
            has_relatives_in_canada = gr.Checkbox(
                label="I have close relatives in Canada",
                value=False,
            )

    with gr.Row():
        submit_btn = gr.Button("Find PR Programs", variant="primary")
        clear_btn = gr.Button("Clear", variant="secondary")
        
    output = gr.JSON(label="Collected profile")

    submit_btn.click(
        collect_profile,
        inputs=[
            age,
            country_residence,
            marital_status,
            spouse_accompanying,
            highest_education,
            has_eca,
            total_experience_years,
            canadian_experience_years,
            primary_occupation,
            language,
            test_type,
            clb_level,
            target_province,
            has_job_offer,
            has_canadian_study,
            has_relatives_in_canada,
        ],
        outputs=output,
    )

    clear_btn.click(
        clear_form,
        inputs=None,
        outputs=[
            age,
            country_residence,
            marital_status,
            spouse_accompanying,
            highest_education,
            has_eca,
            total_experience_years,
            canadian_experience_years,
            primary_occupation,
            language,
            test_type,
            clb_level,
            target_province,
            has_job_offer,
            has_canadian_study,
            has_relatives_in_canada,
            output,
        ],
    )
