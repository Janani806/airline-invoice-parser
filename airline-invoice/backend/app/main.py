from fastapi import FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session, select, func
from pathlib import Path
from .db import init_db, engine
from .models import Passenger, Invoice
from .parser import parse_pdf

app = FastAPI(title="Airline Invoice API")

# Allow frontend React app to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Folder where your invoice PDFs are stored
INVOICE_DIR = Path(__file__).resolve().parents[1] / "invoice"
INVOICE_DIR.mkdir(exist_ok=True)

@app.on_event("startup")
def startup():
    # Initialize DB tables
    init_db()
    # Load passenger list (if empty, create dummy data for testing)
    with Session(engine) as session:
        if not session.exec(select(Passenger)).all():
            passengers = [
                Passenger(name="John Doe", booking_ref="ABC123", download_status="Pending", parse_status="Pending"),
                Passenger(name="Jane Smith", booking_ref="XYZ789", download_status="Pending", parse_status="Pending"),
            ]
            session.add_all(passengers)
            session.commit()

# Get all passengers
@app.get("/api/passengers")
def get_passengers():
    with Session(engine) as session:
        return session.exec(select(Passenger)).all()

@app.post("/api/download/{passenger_id}")
def download_invoice(passenger_id: int):
    with Session(engine) as session:
        passenger = session.get(Passenger, passenger_id)
        if not passenger:
            raise HTTPException(404, "Passenger not found")

        # Look for any PDF in the invoices folder that contains the booking_ref
        pdf_files = list(INVOICE_DIR.glob("*.pdf"))
        matched_file = None

        for pdf in pdf_files:
            if passenger.booking_ref.lower() in pdf.name.lower():
                matched_file = pdf
                break

        if matched_file:
            passenger.pdf_path = str(matched_file)
            passenger.download_status = "Success"
        else:
            passenger.download_status = "Not Found"

        session.add(passenger)
        session.commit()
        return {
            "status": passenger.download_status,
            "file": matched_file.name if matched_file else None
        }



# Parse a downloaded invoice
@app.post("/api/parse/{passenger_id}")
def parse_invoice(passenger_id: int):
    with Session(engine) as session:
        passenger = session.get(Passenger, passenger_id)
        if not passenger or not passenger.pdf_path:
            raise HTTPException(404, "PDF not found")

        try:
            parsed = parse_pdf(Path(passenger.pdf_path))
            invoice = Invoice(passenger_id=passenger.id, **parsed)
            passenger.parse_status = "Success"
            session.add(invoice)
            session.add(passenger)
            session.commit()
            return {"status": "Success", "invoice": parsed}
        except Exception as e:
            passenger.parse_status = "Error"
            session.add(passenger)
            session.commit()
            raise HTTPException(500, f"Parse failed: {str(e)}")

# List all invoices
@app.get("/api/invoices")
def list_invoices():
    with Session(engine) as session:
        return session.exec(select(Invoice)).all()

# Airline-wise totals
@app.get("/api/summary")
def invoice_summary():
    with Session(engine) as session:
        result = session.exec(
            select(Invoice.airline, func.sum(Invoice.amount)).group_by(Invoice.airline)
        ).all()
        return [{"airline": r[0], "total_amount": r[1]} for r in result]

# High-value invoices
@app.get("/api/high-value/{threshold}")
def high_value_invoices(threshold: float):
    with Session(engine) as session:
        invoices = session.exec(select(Invoice).where(Invoice.amount > threshold)).all()
        return invoices

# Serve PDF file
@app.get("/api/pdf/{passenger_id}")
def get_pdf(passenger_id: int):
    with Session(engine) as session:
        passenger = session.get(Passenger, passenger_id)
        if not passenger or not passenger.pdf_path:
            raise HTTPException(404, "PDF not found")
        path = Path(passenger.pdf_path)
        return Response(content=path.read_bytes(), media_type="application/pdf")
