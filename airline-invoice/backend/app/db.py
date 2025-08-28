from sqlmodel import SQLModel, create_engine, Session
from pathlib import Path

# Create a SQLite database in the backend folder
DB_FILE = Path(__file__).resolve().parents[1] / "data.sqlite"
engine = create_engine(f"sqlite:///{DB_FILE}", echo=False)

def init_db():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session

