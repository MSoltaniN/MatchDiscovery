from pathlib import Path
from pydantic import BaseModel, Field
import json

class SearchProfile(BaseModel):
    goal: str = Field(default="", max_length=500)
    criteria: str = Field(default="", max_length=2000)
    age: str = Field(default="", max_length=100)
    lang: str = Field(default="", max_length=100)
    geo: str = Field(default="", max_length=300)

def load_profile(path: Path):
    return SearchProfile.model_validate_json(path.read_text(encoding="utf-8")) if path.exists() else SearchProfile()

def save_profile(path: Path, profile: SearchProfile):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(profile.model_dump_json(), encoding="utf-8")
    temp.replace(path)

def community_topic(profile: SearchProfile):
    return json.dumps({"goal": profile.goal, "community_topics": profile.criteria, "language": profile.lang, "region": profile.geo}, ensure_ascii=False)
