from pydantic import BaseModel, Field, field_validator
from typing import Optional, List


class UserProfile(BaseModel):
    # 1: Education level
    education_level: str = Field(
        ...,
        description="Highest completed education level, e.g. High School, Diploma, Bachelor, Master, PhD",
    )

    # 2: Total Work experience
    total_years_experience: int = Field(
        ...,
        ge=0,
        description="Total years of full-time (or equivalent) work experience",
    )

    # 3: Language
    clb_overall: Optional[int] = Field(
        None,
        description="Overall CLB/NCLC equivalent score; None if not tested yet",
    )

    # 4: Total Canadian Work experience
    canadian_years_experience: int = Field(
        0,
        ge=0,
        description="Years of work experience gained inside Canada",
    )

    # 5: Current country
    current_country: str = Field(..., description="Current country of residence")

    # 6: Current Province
    current_province: Optional[str] = Field(
        None,
        description="Current province if in Canada; otherwise leave empty",
    )

    # 7: Job offer
    has_job_offer: bool = Field(
        False,
        description="True if you have a valid job offer in Canada",
    )

    # 8: Occupation
    occupation: Optional[str] = Field(
        None,
        description="Main occupation or job title, e.g. Software Engineer, Nurse, Electrician",
    )

    # 9: Age
    age: Optional[int] = Field(
        None,
        ge=18,
        le=70,
        description="Age in years; mainly used for Express Entry scoring",
    )

    # 10: Settlement funds (optional but helpful)
    has_settlement_funds: Optional[bool] = Field(
        None,
        description="Can you show required settlement funds if needed? True/False/None for not sure",
    )

    # 11: Optional provice you user prefer
    target_provinces: Optional[List[str]] = Field(
        None,
        description="Optional list of provinces you prefer (e.g. ['Ontario', 'BC'])",
    )

    @field_validator("canadian_years_experience")
    @classmethod
    def canadian_exp_not_more_than_total(cls, v, values):
        total = values.get("total_years_experience")
        if total is not None and v > total:
            raise ValueError("Canadian years of experience cannot exceed total years of experience")
        return v

    @property
    def is_in_canada(self) -> bool:
        return isinstance(self.current_country, str) and self.current_country.lower().startswith("canada")

