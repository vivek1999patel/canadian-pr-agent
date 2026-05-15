from pydantic import BaseModel, Field, field_validator, ValidationInfo
from typing import Optional, List


class UserProfile(BaseModel):
    # 1. Current Country (required)
    current_country: str = Field(
        ...,
        description="Current country of residence",
    )

    # 2. Current Province (conditional: only if in Canada)
    current_province: Optional[str] = Field(
        None,
        description="Current province if living in Canada; otherwise None",
    )

    # 3. Canadian Education (Yes/No)
    has_canadian_education: bool = Field(
        False,
        description="True if you have education completed in Canada",
    )

    # 4. Highest Education Level (required)
    education_level: str = Field(
        ...,
        description="Highest completed education level, e.g. High School, Diploma, Bachelor, Master, PhD",
    )

    # 5. Total Work Experience (can be 0)
    total_years_experience: int = Field(
        0,
        ge=0,
        description="Total years of full-time (or equivalent) work experience",
    )

    # 6. Canadian Work Experience (can be 0)
    canadian_years_experience: int = Field(
        0,
        ge=0,
        description="Years of full-time work experience gained inside Canada",
    )

    # 7. Current Occupation (optional string)
    occupation: Optional[str] = Field(
        None,
        description="Current occupation or job title, e.g. Software Engineer, Nurse",
    )

    @field_validator("canadian_years_experience")
    @classmethod
    def validate_canadian_exp(cls, v: int, info: ValidationInfo) -> int:
        total = info.data.get("total_years_experience")
        if total is not None and v > total:
            raise ValueError(
                "Canadian work experience cannot exceed total work experience"
            )
        return v

    @field_validator("current_province")
    @classmethod
    def validate_province_conditional(
        cls, v: Optional[str], info: ValidationInfo
    ) -> Optional[str]:
        country = info.data.get("current_country")
        if v is not None and not (
            isinstance(country, str) and country.lower().startswith("canada")
        ):
            raise ValueError(
                "current_province should only be set if current_country is Canada"
            )
        return v

    @property
    def is_in_canada(self) -> bool:
        """Helper: True if user is currently in Canada"""
        return isinstance(
            self.current_country, str
        ) and self.current_country.lower().startswith("canada")
