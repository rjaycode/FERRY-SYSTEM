"""
Shared data module for ferry system with MySQL database integration
"""

import os
import qrcode
import datetime
from PIL import Image, ImageDraw, ImageFont
from db_config import TicketDB, SettingsDB, DatabaseConfig

# Constants
QR_FOLDER = "qr_codes"
os.makedirs(QR_FOLDER, exist_ok=True)

class Traveler:
    def __init__(self, traveler_id, name, status, is_local, destination, fare, qr_filename, is_paid=False, is_pwd=False):
        self.traveler_id = traveler_id
        self.name = name
        self.status = status
        self.is_local = is_local
        self.destination = destination
        self.fare = fare
        self.qr_filename = qr_filename
        self.is_paid = is_paid
        self.is_pwd = is_pwd

class FerrySystem:
    def __init__(self):
        self.travelers = []
        self.is_summer = False
        self.departure_time = None
        self.load_from_database()
    
    def format_id(self, num):
        """Format ID as 000-001"""
        thousands = num // 1000
        remainder = num % 1000
        return f"{thousands:03d}-{remainder:03d}"

    def load_from_database(self):
        """Load data from MySQL database"""
        try:
            # Load departure time from settings
            self.departure_time = SettingsDB.get_departure_time()
            
            # Load all tickets from database
            tickets = TicketDB.get_all_tickets()
            
            # Clear existing travelers
            self.travelers = []
            
            if tickets:
                print(f"Loading {len(tickets)} travelers from database...")
                for ticket in tickets:
                    traveler = Traveler(
                        ticket['traveler_id'],
                        ticket['full_name'],
                        ticket['status'],
                        bool(ticket['is_local']),
                        ticket['destination'],
                        float(ticket['fare']),
                        ticket['qr_filename'],
                        bool(ticket['is_verified']),
                        bool(ticket['is_pwd'])
                    )
                    self.travelers.append(traveler)
                print(f"✓ Loaded {len(self.travelers)} travelers successfully!")
            else:
                print("No travelers found in database.")
        except Exception as e:
            print(f"Error loading from database: {e}")
            print("Make sure XAMPP MySQL is running and database is imported!")

    def generate_unique_id(self):
        """Generate next traveler ID from database"""
        return TicketDB.get_next_id()

    def calculate_fare_by_status(self, status):
        status = status.lower()
        if status == "senior":
            fare = 104.00
        elif status == "student":
            fare = 116.00
        elif status == "child":
            fare = 72.00
        elif status == "infant":
            fare = 0.00
        else:
            fare = 160.00

        if self.is_summer:
            fare *= 0.90

        return fare

    def register_traveler(self, name, status, is_local, destination, is_pwd=False, departure_time=None):
        raw_id = self.generate_unique_id()
        traveler_id = self.format_id(int(raw_id)) if raw_id.isdigit() else raw_id
        base_fare = self.calculate_fare_by_status(status)
        env_fee = 0.00 if is_local else 50.00

        if is_pwd:
            base_fare = base_fare * 0.80

        total_fare = base_fare + env_fee
        qr_filename = os.path.join(QR_FOLDER, f"traveler_{traveler_id}_ticket.png")

        # Always get the latest departure_time from the database
        latest_departure_time = SettingsDB.get_departure_time()
        if not latest_departure_time:
            latest_departure_time = departure_time

        # Create traveler object
        traveler = Traveler(traveler_id, name, status, is_local, destination, total_fare, qr_filename, is_pwd=is_pwd)

        # Generate QR code first
        self.generate_qr_code(traveler, base_fare, env_fee, total_fare, latest_departure_time)

        # Insert into database
        try:
            print(f"Registering traveler {traveler_id} to database...")
            result = TicketDB.insert_ticket(
                traveler_id,
                name,
                status,
                is_local,
                destination,
                is_pwd,
                total_fare,
                latest_departure_time,
                qr_filename
            )
            print("Insert result for ticket_logs:", result)
            # Also insert into users table (already handled in insert_ticket)
            formatted_id = self.format_id(int(traveler_id)) if traveler_id.isdigit() else traveler_id
            user_id_result = TicketDB.get_user_id(traveler_id)
            print("User ID fetched after insert:", user_id_result)
            if result:
                print(f"✓ Traveler {traveler_id} saved to database successfully!")
            else:
                print(f"✗ Traveler {traveler_id} NOT saved to database!")
            # Add to local list
            self.travelers.append(traveler)
        except Exception as e:
            print(f"✗ Error saving to database: {e}")
            print("Traveler data saved locally only.")
        return traveler.traveler_id, traveler.qr_filename
    def generate_qr_code(self, t, base, env, total, departure_time=None):
        paid_status = "✓ VERIFIED" if t.is_paid else "Not Verified"
        pwd_status = "PWD: Yes (20% Discount Applied)" if t.is_pwd else "PWD: No"
        
        if departure_time:
            try:
                hour, minute = map(int, departure_time.split(':'))
                ampm = 'PM' if hour >= 12 else 'AM'
                hour12 = hour % 12 or 12
                departure_display = f"{hour12}:{minute:02d} {ampm}"
            except:
                departure_display = "Not Set"
        else:
            departure_display = "Not Set"
        
        qr_data = (
            f"=== Montenegro Ferry Ticket ===\n"
            f"Traveler ID: {t.traveler_id}\n"
            f"Name: {t.name}\n"
            f"Status: {t.status.title()}\n"
            f"Local: {'Yes' if t.is_local else 'No'}\n"
            f"{pwd_status}\n"
            f"Destination: {t.destination.title()}\n"
            f"Departure Time: {departure_display}\n"
            f"Fare: ₱{int(base)}.00\n"
            f"Environmental Fee: ₱{int(env)}.00\n"
            f"Total Fare: ₱{int(total)}.00\n"
            f"Verification Status: {paid_status}\n"
            f"Issue Date: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )

        qr = qrcode.QRCode(version=1, box_size=10, border=2)
        qr.add_data(qr_data)
        qr.make(fit=True)
        qr_img = qr.make_image(fill_color="black", back_color="white")

        ticket_width = 1080
        ticket_height = 1920
        ticket = Image.new('RGB', (ticket_width, ticket_height), 'white')
        draw = ImageDraw.Draw(ticket)

        qr_size = 800
        qr_img = qr_img.resize((qr_size, qr_size), Image.Resampling.LANCZOS)

        qr_x = (ticket_width - qr_size) // 2
        qr_y = 400
        ticket.paste(qr_img, (qr_x, qr_y))

        try:
            font = ImageFont.truetype("arial.ttf", 80)
        except:
            font = ImageFont.load_default()

        text = f"Traveler ID: {t.traveler_id}"
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_x = (ticket_width - text_width) // 2
        text_y = qr_y + qr_size + 80

        draw.text((text_x, text_y), text, fill='black', font=font)
        ticket.save(t.qr_filename)

    def get_all_travelers(self):
        # Reload from database to get latest data
        self.load_from_database()
        
        data = []
        for t in self.travelers:
            data.append({
                "traveler_id": t.traveler_id,
                "name": t.name,
                "status": t.status,
                "is_local": t.is_local,
                "destination": t.destination,
                "fare": t.fare,
                "qr_filename": t.qr_filename,
                "is_paid": t.is_paid,
                "is_pwd": t.is_pwd
            })
        return data

    def mark_as_paid(self, traveler_id, departure_time=None):
        """Mark ticket as verified in database"""
        try:
            # Update in database
            TicketDB.verify_ticket(traveler_id)
            
            # Update local object and regenerate QR
            for t in self.travelers:
                if t.traveler_id == traveler_id:
                    t.is_paid = True
                    base_fare = self.calculate_fare_by_status(t.status)
                    if t.is_pwd:
                        base_fare = base_fare * 0.80
                    env_fee = 0.00 if t.is_local else 50.00
                    total_fare = t.fare
                    self.generate_qr_code(t, base_fare, env_fee, total_fare, departure_time)
                    return True
            return True
        except Exception as e:
            print(f"Error marking as paid: {e}")
            return False
    
    def save_departure_time(self, time):
        """Save departure time to settings"""
        self.departure_time = time
        SettingsDB.set_departure_time(time)
