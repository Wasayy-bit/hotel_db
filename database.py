from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
import os
from dotenv import load_dotenv
from bson.objectid import ObjectId
from datetime import datetime

load_dotenv()

MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017/hotel_booking")

# MongoDB client
client = None
db = None


def connect_to_mongo():
    """Connect to MongoDB"""
    global client, db
    try:
        client = MongoClient(MONGODB_URL, serverSelectionTimeoutMS=5000)
        # Verify connection
        client.admin.command('ping')
        db = client['hotel_booking']
        print("✓ Connected to MongoDB successfully!")
        return True
    except ConnectionFailure as e:
        print(f"✗ Failed to connect to MongoDB: {e}")
        return False


def get_db():
    """Get database connection"""
    return db


def init_db():
    """Initialize database collections"""
    if not connect_to_mongo():
        print("Cannot initialize database - no connection")
        return

    try:
        # Create bookings collection if it doesn't exist
        if 'bookings' not in db.list_collection_names():
            db.create_collection('bookings')
            print("✓ Created bookings collection")

        # Create indexes for better performance
        db.bookings.create_index('email')
        db.bookings.create_index('created_at')
        print("✓ Database indexes created")

    except Exception as e:
        print(f"✗ Error initializing database: {e}")


def insert_booking(booking_data):
    """Insert booking into MongoDB"""
    try:
        booking_dict = booking_data.dict()
        booking_dict['created_at'] = datetime.utcnow()

        result = db.bookings.insert_one(booking_dict)
        return {
            'id': str(result.inserted_id),
            'created_at': booking_dict['created_at'].isoformat()
        }
    except Exception as e:
        print(f"Error inserting booking: {e}")
        return None


def get_all_bookings():
    """Get all bookings from MongoDB"""
    try:
        bookings = []
        for booking in db.bookings.find().sort('created_at', -1):
            booking['_id'] = str(booking['_id'])
            booking['created_at'] = booking['created_at'].isoformat()
            bookings.append(booking)
        return bookings
    except Exception as e:
        print(f"Error fetching bookings: {e}")
        return []


def get_booking_by_id(booking_id):
    """Get single booking by ID"""
    try:
        booking = db.bookings.find_one({'_id': ObjectId(booking_id)})
        if booking:
            booking['_id'] = str(booking['_id'])
            booking['created_at'] = booking['created_at'].isoformat()
            return booking
        return None
    except Exception as e:
        print(f"Error fetching booking: {e}")
        return None