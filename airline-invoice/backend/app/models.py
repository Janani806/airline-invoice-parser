from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime

class Passenger(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    booking_ref: str
    download_status: str = "success"   # since PDFs already exist
    parse_status: str = "pending"
    pdf_path: Optional[str] = None

class Invoice(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    passenger_id: int
    invoice_no: Optional[str] = None
    date: Optional[str] = None
    airline: Optional[str] = None
    amount: Optional[float] = None
    gstin: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

