from pydantic import BaseModel


class LatentTraitInferenceBase(BaseModel):
    question_id: int
    superpower_id: int
    weight: float


class LatentTraitInferenceCreate(LatentTraitInferenceBase):
    pass


class LatentTraitInference(LatentTraitInferenceBase):
    id: int

    class Config:
        from_attributes = True
