from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from models import BookingCreate
from database import init_db, insert_booking, get_all_bookings, get_booking_by_id
import os

# Initialize FastAPI app
app = FastAPI(title="Hotel Booking System")

# Mount static files (CSS, JS, images)
app.mount("/static", StaticFiles(directory="static"), name="static")

# Setup templates
templates = Jinja2Templates(directory="templates")


# Initialize database on startup
@app.on_event("startup")
async def startup():
    init_db()
    print("🚀 Server started successfully!")


# Home page - Display form
@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    """Display the hotel booking form"""
    return templates.TemplateResponse("index.html", {"request": request})


# Book endpoint - Handle form submission
@app.post("/book")
async def book_hotel(booking: BookingCreate):
    """Process booking and save to database"""
    result = insert_booking(booking)

    if result:
        return {
            "success": True,
            "message": "Booking confirmed!",
            "booking_id": result['id'],
            "created_at": result['created_at']
        }
    else:
        return {
            "success": False,
            "message": "Error saving booking. Please try again."
        }


# Get all bookings - API endpoint
@app.get("/api/bookings")
async def get_bookings():
    """Get all bookings"""
    bookings = get_all_bookings()
    return {
        "success": True,
        "data": bookings,
        "total": len(bookings)
    }


# Get single booking
@app.get("/api/booking/{booking_id}")
async def get_booking(booking_id: str):
    """Get single booking by ID"""
    booking = get_booking_by_id(booking_id)
    if booking:
        return {
            "success": True,
            "data": booking
        }
    else:
        return {
            "success": False,
            "message": "Booking not found"
        }


# Health check
@app.get("/health")
async def health_check():
    return {"status": "ok", "message": "Server is running"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)