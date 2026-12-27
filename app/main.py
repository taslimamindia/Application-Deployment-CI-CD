from typing import Annotated

from fastapi import Depends, FastAPI, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_session
from app.models import Note

app = FastAPI()


class NoteCreate(BaseModel):
    titre: str = Field(min_length=1, max_length=200)


class NoteResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    titre: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/notes", response_model=NoteResponse, status_code=status.HTTP_201_CREATED)
def create_note(note: NoteCreate, session: Annotated[Session, Depends(get_session)]):
    db_note = Note(titre=note.titre)
    session.add(db_note)
    session.commit()
    session.refresh(db_note)
    return db_note


@app.get("/notes", response_model=list[NoteResponse])
def list_notes(session: Annotated[Session, Depends(get_session)]):
    return session.scalars(select(Note).order_by(Note.id)).all()