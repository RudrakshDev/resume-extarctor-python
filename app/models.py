from pydantic import BaseModel, Field
from typing import List, Optional

class ResumeData(BaseModel):
    name: Optional[str] = Field(None, description="Full name of the person")
    college: Optional[str] = Field(None, description="College or university name")
    projects: List[str] = Field(default_factory=list, description="List of projects")
    achievements: List[str] = Field(default_factory=list, description="List of achievements")
    contact: Optional[str] = Field(None, description="Contact number or email")
