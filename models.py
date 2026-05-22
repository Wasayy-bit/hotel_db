from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class BookingCreate(BaseModel):
    """Model for creating a new booking"""
    full_name: str
    email: str
    phone: str
    checkin_date: str
    checkout_date: str
    room_type: str
    num_guests: int
    special_requests: Optional[str] = None


class Booking(BookingCreate):
    """Model for displaying booking from database"""
    id: str
    created_at: str

    class Config:
        from_attributes = True