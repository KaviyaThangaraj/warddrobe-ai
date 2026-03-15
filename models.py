from typing import Optional, List

from pydantic import BaseModel


class MeasurementsInput(BaseModel):
    height: Optional[str] = None
    weight: Optional[str] = None
    body_type: Optional[str] = None
    skin_tone: Optional[str] = None
    waist: Optional[str] = None
    hip: Optional[str] = None
    shoulder: Optional[str] = None


class PreferencesInput(BaseModel):
    avoid: Optional[List[str]] = None
    favorite_colors: Optional[List[str]] = None
    style: Optional[str] = None


class ProfileUpdateInput(BaseModel):
    measurements: Optional[MeasurementsInput] = None
    preferences: Optional[PreferencesInput] = None

