from pydantic import BaseModel
from typing import Optional, List

class UserProfile(BaseModel):
    age: Optional[int] = None
    country_of_citizenship: Optional[str] = None
    current_country: Optional[str] = None
    current_province_in_canada: Optional[str] = None  # if in Canada
    education_level: Optional[str] = None             # e.g. "Bachelor", "Master", "PhD"
    years_of_experience: Optional[float] = None
    canadian_experience_years: Optional[float] = None
    noc_teer: Optional[str] = None                    # e.g. "TEER 1"
    clb_overall: Optional[float] = None               # overall best CLB
    has_job_offer: bool = False
    has_proof_of_funds: bool = False
    proof_of_funds_amount_cad: Optional[float] = None
    inland_outland_scope: Optional[str] = None        # "Inland", "Outland", "Inland and outland"
    target_provinces: Optional[List[str]] = None      # e.g. ["Ontario", "Manitoba"]
