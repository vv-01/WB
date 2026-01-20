from pydantic import BaseModel


class SuperpowerBase(BaseModel):
    sub_type: str
    type: str
    in_flow: str
    out_of_flow: str
    likes: str
    dislikes: str
    challenges: str
    brought_alive_by: str


class SuperpowerCreate(SuperpowerBase):
    pass


class Superpower(SuperpowerBase):
    id: int

    class Config:
        from_attributes = True
