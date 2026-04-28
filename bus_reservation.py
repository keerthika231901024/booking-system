"""
Bus Reservation System - Simple GUI Application
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
from typing import Optional, Dict, List


class Bus:
    """Bus class with seat management"""
    
    def __init__(self, bus_id: str, bus_number: str, bus_type: str, total_seats: int):
        self.bus_id = bus_id
        self.bus_number = bus_number
        self.bus_type = bus_type
        self.total_seats = total_seats
        self.seat_map: Dict[str, Optional[str]] = {}
        self._initialize_seat_map()
    
    def _initialize_seat_map(self):
        for seat_num in range(1, self.total_seats + 1):
            self.seat_map[str(seat_num)] = None
    
    def get_seat_map(self) -> Dict[str, Optional[str]]:
        return self.seat_map
    
    def get_available_seats(self) -> List[str]:
        return [seat for seat, passenger in self.seat_map.items() if passenger is None]
    
    def assign_seat(self, seat_number: str, passenger_id: str) -> bool:
        if seat_number not in self.seat_map:
            return False
        if self.seat_map[seat_number] is not None:
            return False
        self.seat_map[seat_number] = passenger_id
        return True
    
    def release_seat(self, seat_number: str):
        if seat_number in self.seat_map:
            self.seat_map[seat_number] = None


class Route:
    """Route class"""
    
    def __init__(self, route_id: str, source: str, destination: str, distance: float, stops: List[str] = None):
        self.route_id = route_id
        self.source = source
        self.destination = destination
        self.distance = distance
        self.stops = stops if stops else []


class Schedule:
    """Schedule class"""
    
    def __init__(self, schedule_id: str, bus: Bus, route: Route, departure_time: datetime, arrival_time: datetime, fare: float):
        self.schedule_id = schedule_id
        self.bus = bus
        self.route = route
        self.departure_time = departure_time
        self.arrival_time = arrival_time
        self.fare = fare
    
    def is_available(self) -> bool:
        return len(self.bus.get_available_seats()) > 0
    
    def get_available_seats_count(self) -> int:
        return len(self.bus.get_available_seats())


class Passenger:
    """Passenger class"""
    
    def __init__(self, passenger_id: str, name: str, phone: str, email: str = ""):
        self.passenger_id = passenger_id
        self.name = name
        self.phone = phone
        self.email = email


class Booking:
    """Booking class"""
    
    def __init__(self, booking_id: str, passenger: Passenger, schedule: Schedule, seat_number: str, fare: float):
        self.booking_id = booking_id
        self.passenger = passenger
        self.schedule = schedule
        self.seat_number = seat_number
        self.fare = fare
        self.booking_time = datetime.now()
        self.status = "Confirmed"
    
    def cancel(self):
        self.status = "Cancelled"
        self.schedule.bus.release_seat(self.seat_number)


class BusReservationSystem:
    """Main system"""
    
    def __init__(self):
        self.buses: Dict[str, Bus] = {}
        self.routes: Dict[str, Route] = {}
        self.schedules: Dict[str, Schedule] = {}
        self.passengers: Dict[str, Passenger] = {}
        self.bookings: Dict[str, Booking] = {}
        self._init_sample_data()
    
    def _init_sample_data(self):
        # Routes
        r1 = Route("R001", "Mumbai", "Pune", 150, ["Thane", "Kalyan"])
        r2 = Route("R002", "Mumbai", "Nashik", 170, ["Thane"])
        r3 = Route("R003", "Pune", "Mumbai", 150, ["Kalyan", "Thane"])
        r4 = Route("R004", "Delhi", "Jaipur", 280, ["Gurgaon"])
        
        self.routes = {r.route_id: r for r in [r1, r2, r3, r4]}
        
        # Buses
        b1 = Bus("B001", "MH01-A-1234", "AC", 20)
        b2 = Bus("B002", "MH01-B-5678", "Non-AC", 30)
        b3 = Bus("B003", "DL01-C-9012", "AC", 15)
        b4 = Bus("B004", "RJ01-D-3456", "AC", 25)
        
        self.buses = {b.bus_id: b for b in [b1, b2, b3, b4]}
        
        # Schedules
        now = datetime.now()
        s1 = Schedule("S001", b1, r1, now + timedelta(hours=24), now + timedelta(hours=27), 500)
        s2 = Schedule("S002", b2, r1, now + timedelta(hours=48), now + timedelta(hours=51), 300)
        s3 = Schedule("S003", b3, r2, now + timedelta(hours=12), now + timedelta(hours=15), 450)
        s4 = Schedule("S004", b4, r4, now + timedelta(hours=36), now + timedelta(hours=40), 600)
        
        self.schedules = {s.schedule_id: s for s in [s1, s2, s3, s4]}
    
    def register_passenger(self, name: str, phone: str, email: str = "") -> Passenger:
        pid = f"P{len(self.passengers) + 1:03d}"
        p = Passenger(pid, name, phone, email)
        self.passengers[pid] = p
        return p
    
    def search_routes(self, source: str, destination: str) -> List[Schedule]:
        results = []
        for s in self.schedules.values():
            if (s.route.source.lower() == source.lower() and 
                s.route.destination.lower() == destination.lower() and s.is_available()):
                results.append(s)
        return results
    
    def book_seat(self, passenger_id: str, schedule_id: str, seat_number: str) -> Optional[Booking]:
        if passenger_id not in self.passengers or schedule_id not in self.schedules:
            return None
        
        schedule = self.schedules[schedule_id]
        if not schedule.bus.assign_seat(seat_number, passenger_id):
            return None
        
        bid = f"BK{len(self.bookings) + 1:04d}"
        booking = Booking(bid, self.passengers[passenger_id], schedule, seat_number, schedule.fare)
        self.bookings[bid] = booking
        return booking
    
    def cancel_booking(self, booking_id: str) -> Optional[float]:
        if booking_id not in self.bookings:
            return None
        
        booking = self.bookings[booking_id]
        if booking.status == "Cancelled":
            return None
        
        hours_before = (booking.schedule.departure_time - datetime.now()).total_seconds() / 3600
        
        if hours_before >= 48:
            refund_pct = 100
        elif hours_before >= 24:
            refund_pct = 75
        elif hours_before >= 12:
            refund_pct = 50
        elif hours_before >= 6:
            refund_pct = 25
        else:
            refund_pct = 0
        
        refund = (booking.fare * refund_pct) / 100
        booking.cancel()
        return refund


class BusReservationGUI:
    """GUI Application"""
    
    def __init__(self, root):
        self.system = BusReservationSystem()
        self.root = root
        self.root.title("Bus Reservation System")
        self.root.geometry("600x500")
        self.root.configure(bg="#f0f0f0")
        
        self.current_passenger_id = None
        
        self.show_home()
    
    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()
    
    def create_header(self, text):
        header = tk.Frame(self.root, bg="#2c3e50", height=50)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        lbl = tk.Label(header, text=text, font=("Arial", 18, "bold"), 
                       bg="#2c3e50", fg="white")
        lbl.pack(pady=12)
    
    def create_button(self, parent, text, command, bg="#3498db"):
        btn = tk.Button(parent, text=text, command=command, font=("Arial", 11),
                       bg=bg, fg="white", relief=tk.FLAT, padx=15, pady=6)
        return btn
    
    def show_home(self):
        self.clear_window()
        self.create_header("Bus Reservation System")
        
        main_frame = tk.Frame(self.root, bg="#f0f0f0")
        main_frame.pack(expand=True, fill=tk.BOTH, padx=30, pady=20)
        
        buttons = [
            ("Search Buses", lambda: self.show_search(), "#27ae60"),
            ("Register / Login", lambda: self.show_register(), "#3498db"),
            ("Book Ticket", lambda: self.show_booking(), "#e67e22"),
            ("Cancel Booking", lambda: self.show_cancel(), "#e74c3c"),
            ("My Bookings", lambda: self.show_my_bookings(), "#9b59b6"),
            ("View All Buses", lambda: self.show_buses(), "#1abc9c"),
            ("Cancellation Policy", lambda: self.show_policy(), "#95a5a6"),
        ]
        
        for i, (text, cmd, color) in enumerate(buttons):
            btn = self.create_button(main_frame, text, cmd, color)
            btn.pack(fill=tk.X, pady=5)
    
    def show_search(self):
        self.clear_window()
        self.create_header("Search Buses")
        
        frame = tk.Frame(self.root, bg="#f0f0f0")
        frame.pack(expand=True, fill=tk.BOTH, padx=30, pady=20)
        
        # Show available routes as hints
        tk.Label(frame, text="Available Routes:", font=("Arial", 10, "bold"), bg="#f0f0f0").pack(anchor=tk.W)
        
        routes_frame = tk.Frame(frame, bg="#f0f0f0")
        routes_frame.pack(fill=tk.X, pady=(0,10))
        
        unique_routes = set()
        for s in self.system.schedules.values():
            route_key = (s.route.source, s.route.destination)
            unique_routes.add(route_key)
        
        for src, dst in sorted(unique_routes):
            tk.Label(routes_frame, text=f"  {src} ➝ {dst}", font=("Arial", 9), 
                    bg="#f0f0f0", fg="#27ae60").pack(anchor=tk.W)
        
        tk.Label(frame, text="From:", font=("Arial", 11), bg="#f0f0f0").pack(anchor=tk.W)
        from_entry = tk.Entry(frame, font=("Arial", 11), width=25)
        from_entry.pack(pady=3)
        
        tk.Label(frame, text="To:", font=("Arial", 11), bg="#f0f0f0").pack(anchor=tk.W)
        to_entry = tk.Entry(frame, font=("Arial", 11), width=25)
        to_entry.pack(pady=3)
        
        result_frame = tk.Frame(frame, bg="#f0f0f0")
        result_frame.pack(fill=tk.BOTH, expand=True, pady=15)
        
        def search():
            for widget in result_frame.winfo_children():
                widget.destroy()
            
            src = from_entry.get().strip()
            dst = to_entry.get().strip()
            
            if not src or not dst:
                tk.Label(result_frame, text="Please enter both source and destination!", 
                        font=("Arial", 11), bg="#f0f0f0", fg="red").pack()
                return
            
            # Case-insensitive search
            results = [s for s in self.system.schedules.values() 
                      if s.route.source.lower() == src.lower() 
                      and s.route.destination.lower() == dst.lower()
                      and s.is_available()]
            
            if not results:
                tk.Label(result_frame, text="No buses found! Try different cities.", 
                        font=("Arial", 11), bg="#f0f0f0", fg="red").pack()
            else:
                for s in results:
                    info = f"🚌 {s.bus.bus_number} | {s.bus.bus_type} | Rs.{s.fare} | {s.get_available_seats_count()} seats | ID: {s.schedule_id}"
                    tk.Label(result_frame, text=info, font=("Arial", 10), 
                            bg="#e8f6f3", fg="#2c3e50", relief=tk.GROOVE, padx=8, pady=4).pack(fill=tk.X, pady=3)
        
        btn = self.create_button(frame, "Search Buses", search, "#27ae60")
        btn.pack(pady=5)
        
        # Show all available buses button
        def show_all():
            for widget in result_frame.winfo_children():
                widget.destroy()
            
            available = [s for s in self.system.schedules.values() if s.is_available()]
            
            if not available:
                tk.Label(result_frame, text="No buses available!", font=("Arial", 11), 
                        bg="#f0f0f0", fg="red").pack()
            else:
                for s in available:
                    info = f"🚌 {s.route.source} ➝ {s.route.destination} | {s.bus.bus_number} | {s.bus.bus_type} | Rs.{s.fare} | {s.get_available_seats_count()} seats | ID: {s.schedule_id}"
                    tk.Label(result_frame, text=info, font=("Arial", 10), 
                            bg="#e8f6f3", fg="#2c3e50", relief=tk.GROOVE, padx=8, pady=4).pack(fill=tk.X, pady=3)
        
        all_btn = self.create_button(frame, "Show All Available Buses", show_all, "#1abc9c")
        all_btn.pack(pady=3)
        
        back_btn = self.create_button(frame, "Back", self.show_home, "#7f8c8d")
        back_btn.pack(pady=5)
    
    def show_register(self):
        self.clear_window()
        self.create_header("Register / Login")
        
        frame = tk.Frame(self.root, bg="#f0f0f0")
        frame.pack(expand=True, fill=tk.BOTH, padx=30, pady=20)
        
        # Registration section
        reg_frame = tk.LabelFrame(frame, text="New Passenger Registration", font=("Arial", 11, "bold"),
                                  bg="#f0f0f0", fg="#2c3e50")
        reg_frame.pack(fill=tk.X, pady=(0,20))
        
        tk.Label(reg_frame, text="Name:", font=("Arial", 10), bg="#f0f0f0").pack(anchor=tk.W, padx=10, pady=(10,0))
        name_entry = tk.Entry(reg_frame, font=("Arial", 11), width=25)
        name_entry.pack(pady=3, padx=10)
        
        tk.Label(reg_frame, text="Phone:", font=("Arial", 10), bg="#f0f0f0").pack(anchor=tk.W, padx=10)
        phone_entry = tk.Entry(reg_frame, font=("Arial", 11), width=25)
        phone_entry.pack(pady=3, padx=10)
        
        tk.Label(reg_frame, text="Email (optional):", font=("Arial", 10), bg="#f0f0f0").pack(anchor=tk.W, padx=10)
        email_entry = tk.Entry(reg_frame, font=("Arial", 11), width=25)
        email_entry.pack(pady=3, padx=10)
        
        def register():
            if not name_entry.get() or not phone_entry.get():
                messagebox.showerror("Error", "Name and Phone are required!")
                return
            
            p = self.system.register_passenger(name_entry.get(), phone_entry.get(), email_entry.get())
            self.current_passenger_id = p.passenger_id
            messagebox.showinfo("Success", f"✅ Registered Successfully!\n\nYour ID: {p.passenger_id}\nName: {p.name}")
            self.show_home()
        
        btn = self.create_button(reg_frame, "Register", register, "#3498db")
        btn.pack(pady=10)
        
        # Login section
        login_frame = tk.LabelFrame(frame, text="Already Registered? Login", font=("Arial", 11, "bold"),
                                    bg="#f0f0f0", fg="#2c3e50")
        login_frame.pack(fill=tk.X, pady=(0,10))
        
        tk.Label(login_frame, text="Passenger ID:", font=("Arial", 10), bg="#f0f0f0").pack(anchor=tk.W, padx=10, pady=(10,0))
        login_entry = tk.Entry(login_frame, font=("Arial", 11), width=15)
        login_entry.pack(pady=3, padx=10)
        
        def login():
            pid = login_entry.get().strip()
            if pid in self.system.passengers:
                self.current_passenger_id = pid
                messagebox.showinfo("Success", f"✅ Logged in as {self.system.passengers[pid].name}")
                self.show_home()
            else:
                messagebox.showerror("Error", "Passenger not found!")
        
        self.create_button(login_frame, "Login", login, "#9b59b6").pack(pady=10)
        
        # Show current login status
        if self.current_passenger_id:
            tk.Label(frame, text=f"Currently logged in: {self.system.passengers[self.current_passenger_id].name} (ID: {self.current_passenger_id})", 
                    font=("Arial", 10), bg="#27ae60", fg="white", relief=tk.GROOVE, padx=10, pady=5).pack(pady=10)
        
        back_btn = self.create_button(frame, "Back", self.show_home, "#7f8c8d")
        back_btn.pack(pady=10)
    
    def show_booking(self):
        self.clear_window()
        self.create_header("Book Ticket")
        
        frame = tk.Frame(self.root, bg="#f0f0f0")
        frame.pack(expand=True, fill=tk.BOTH, padx=30, pady=20)
        
        if not self.current_passenger_id:
            tk.Label(frame, text="Please register/login first!", font=("Arial", 12), 
                    bg="#f0f0f0", fg="red").pack()
            back_btn = self.create_button(frame, "Back", self.show_home, "#7f8c8d")
            back_btn.pack(pady=20)
            return
        
        tk.Label(frame, text=f"Logged in as: {self.system.passengers[self.current_passenger_id].name}", 
                font=("Arial", 10), bg="#f0f0f0", fg="green").pack(anchor=tk.W)
        
        # Show available schedules
        tk.Label(frame, text="Available Schedules:", font=("Arial", 10, "bold"), 
                bg="#f0f0f0").pack(anchor=tk.W, pady=(10,3))
        
        schedule_var = tk.StringVar()
        
        for s in self.system.schedules.values():
            if s.is_available():
                info = f"{s.schedule_id} | {s.route.source} ➝ {s.route.destination} | {s.bus.bus_type} | Rs.{s.fare} | {s.get_available_seats_count()} seats"
                rb = tk.Radiobutton(frame, text=info, variable=schedule_var, value=s.schedule_id,
                                   font=("Arial", 9), bg="#f0f0f0", activebackground="#f0f0f0")
                rb.pack(anchor=tk.W)
        
        # Seat selection
        tk.Label(frame, text="Select Seat:", font=("Arial", 11, "bold"), bg="#f0f0f0").pack(anchor=tk.W, pady=(15,0))
        
        seat_frame = tk.Frame(frame, bg="#f0f0f0")
        seat_frame.pack(fill=tk.X, pady=5)
        
        # Dropdown for seats
        seat_var = tk.StringVar()
        seat_combo = ttk.Combobox(seat_frame, textvariable=seat_var, font=("Arial", 11), width=10, state="readonly")
        seat_combo.pack(side=tk.LEFT, padx=5)
        
        def update_seats(*args):
            sid = schedule_var.get()
            if sid in self.system.schedules:
                schedule = self.system.schedules[sid]
                available = schedule.bus.get_available_seats()
                seat_combo['values'] = available if available else ["No seats"]
        
        schedule_var.trace("w", update_seats)
        
        def book():
            sid = schedule_var.get()
            seat = seat_var.get()
            
            if not sid:
                messagebox.showerror("Error", "Please select a schedule!")
                return
            
            if not seat or seat == "No seats":
                messagebox.showerror("Error", "Please select a seat!")
                return
            
            booking = self.system.book_seat(self.current_passenger_id, sid, seat)
            
            if booking:
                messagebox.showinfo("Success", f"✅ Booking Confirmed!\n\nBooking ID: {booking.booking_id}\nSeat: {booking.seat_number}\nFare: Rs.{booking.fare}")
                self.show_home()
            else:
                messagebox.showerror("Error", "Booking failed! Please try again.")
        
        btn = self.create_button(frame, "Book Now", book, "#e67e22")
        btn.pack(pady=15)
        
        back_btn = self.create_button(frame, "Back", self.show_home, "#7f8c8d")
        back_btn.pack(pady=5)
    
    def show_cancel(self):
        self.clear_window()
        self.create_header("Cancel Booking")
        
        frame = tk.Frame(self.root, bg="#f0f0f0")
        frame.pack(expand=True, fill=tk.BOTH, padx=30, pady=20)
        
        # Show user's bookings for easy selection
        if self.current_passenger_id:
            bookings = [b for b in self.system.bookings.values() 
                       if b.passenger.passenger_id == self.current_passenger_id and b.status == "Confirmed"]
            
            if bookings:
                tk.Label(frame, text="Select Booking to Cancel:", font=("Arial", 10, "bold"), 
                        bg="#f0f0f0").pack(anchor=tk.W)
                
                booking_var = tk.StringVar()
                
                for b in bookings:
                    info = f"{b.booking_id} | {b.schedule.route.source} ➝ {b.schedule.route.destination} | Seat: {b.seat_number} | Rs.{b.fare}"
                    rb = tk.Radiobutton(frame, text=info, variable=booking_var, value=b.booking_id,
                                       font=("Arial", 9), bg="#f0f0f0", activebackground="#f0f0f0")
                    rb.pack(anchor=tk.W)
                
                def cancel():
                    bid = booking_var.get()
                    if not bid:
                        messagebox.showerror("Error", "Please select a booking!")
                        return
                    
                    refund = self.system.cancel_booking(bid)
                    
                    if refund is not None:
                        messagebox.showinfo("Success", f"✅ Booking Cancelled!\n\nRefund Amount: Rs.{refund:.2f}")
                        self.show_cancel()  # Refresh
                    else:
                        messagebox.showerror("Error", "Booking not found or already cancelled!")
                
                btn = self.create_button(frame, "Cancel Selected Booking", cancel, "#e74c3c")
                btn.pack(pady=15)
            else:
                tk.Label(frame, text="No active bookings to cancel!", font=("Arial", 11), 
                        bg="#f0f0f0", fg="red").pack()
        else:
            tk.Label(frame, text="Please login first!", font=("Arial", 12), 
                    bg="#f0f0f0", fg="red").pack()
        
        # Show refund policy
        policy_frame = tk.LabelFrame(frame, text="Refund Policy", font=("Arial", 10, "bold"),
                                     bg="#f0f0f0", fg="#2c3e50")
        policy_frame.pack(fill=tk.X, pady=15)
        
        policy_text = "48+ hrs: 100%  |  24-48 hrs: 75%  |  12-24 hrs: 50%  |  6-12 hrs: 25%  |  <6 hrs: 0%"
        tk.Label(policy_frame, text=policy_text, font=("Arial", 9), bg="#f0f0f0", fg="#e74c3c").pack(pady=10)
        
        back_btn = self.create_button(frame, "Back", self.show_home, "#7f8c8d")
        back_btn.pack(pady=10)
    
    def show_my_bookings(self):
        self.clear_window()
        self.create_header("My Bookings")
        
        frame = tk.Frame(self.root, bg="#f0f0f0")
        frame.pack(expand=True, fill=tk.BOTH, padx=30, pady=20)
        
        if not self.current_passenger_id:
            tk.Label(frame, text="Please login first!", font=("Arial", 12), 
                    bg="#f0f0f0", fg="red").pack()
            back_btn = self.create_button(frame, "Back", self.show_home, "#7f8c8d")
            back_btn.pack(pady=20)
            return
        
        passenger = self.system.passengers[self.current_passenger_id]
        tk.Label(frame, text=f"Passenger: {passenger.name} | Phone: {passenger.phone}", 
                font=("Arial", 10), bg="#f0f0f0", fg="#2c3e50").pack(anchor=tk.W, pady=(0,10))
        
        bookings = [b for b in self.system.bookings.values() 
                   if b.passenger.passenger_id == self.current_passenger_id]
        
        if not bookings:
            tk.Label(frame, text="📭 No bookings found!", font=("Arial", 12), 
                    bg="#f0f0f0", fg="#7f8c8d").pack()
        else:
            # Separate confirmed and cancelled
            confirmed = [b for b in bookings if b.status == "Confirmed"]
            cancelled = [b for b in bookings if b.status == "Cancelled"]
            
            if confirmed:
                tk.Label(frame, text=f"Active Bookings ({len(confirmed)}):", font=("Arial", 11, "bold"), 
                        bg="#f0f0f0", fg="#27ae60").pack(anchor=tk.W)
                
                for b in confirmed:
                    info = f"🎫 {b.booking_id} | {b.schedule.route.source} ➝ {b.schedule.route.destination}\n   🚌 {b.schedule.bus.bus_number} ({b.schedule.bus.bus_type}) | 💺 Seat: {b.seat_number}\n   💰 Fare: Rs.{b.fare} | Status: ✅ {b.status}"
                    tk.Label(frame, text=info, font=("Arial", 9), bg="#e8f6f3", 
                            justify=tk.LEFT, relief=tk.GROOVE, padx=10, pady=8).pack(fill=tk.X, pady=5)
            
            if cancelled:
                tk.Label(frame, text=f"\nCancelled ({len(cancelled)}):", font=("Arial", 11, "bold"), 
                        bg="#f0f0f0", fg="#e74c3c").pack(anchor=tk.W, pady=(10,0))
                
                for b in cancelled:
                    info = f"❌ {b.booking_id} | {b.schedule.route.source} ➝ {b.schedule.route.destination} | Seat: {b.seat_number} | Rs.{b.fare}"
                    tk.Label(frame, text=info, font=("Arial", 9), bg="#fdedec", 
                            justify=tk.LEFT, relief=tk.GROOVE, padx=10, pady=5).pack(fill=tk.X, pady=3)
        
        back_btn = self.create_button(frame, "Back", self.show_home, "#7f8c8d")
        back_btn.pack(pady=15)
    
    def show_buses(self):
        self.clear_window()
        self.create_header("All Buses")
        
        frame = tk.Frame(self.root, bg="#f0f0f0")
        frame.pack(expand=True, fill=tk.BOTH, padx=30, pady=20)
        
        for b in self.system.buses.values():
            info = f"Bus: {b.bus_number} | Type: {b.bus_type} | Total Seats: {b.total_seats} | Available: {len(b.get_available_seats())}"
            tk.Label(frame, text=info, font=("Arial", 10), bg="#f0f0f0", 
                    relief=tk.GROOVE, padx=8, pady=5).pack(fill=tk.X, pady=3)
        
        back_btn = self.create_button(frame, "Back", self.show_home, "#7f8c8d")
        back_btn.pack(pady=15)
    
    def show_policy(self):
        self.clear_window()
        self.create_header("Cancellation Policy")
        
        frame = tk.Frame(self.root, bg="#f0f0f0")
        frame.pack(expand=True, fill=tk.BOTH, padx=30, pady=20)
        
        policy_text = """
Time Before Departure    Refund
--------------------------------
48+ hours               100%
24-48 hours              75%
12-24 hours              50%
6-12 hours               25%
Less than 6 hours         0%

Refund is calculated based on time
remaining before departure.
        """
        
        tk.Label(frame, text=policy_text, font=("Arial", 11), bg="#f0f0f0", 
                justify=tk.LEFT).pack(anchor=tk.W)
        
        back_btn = self.create_button(frame, "Back", self.show_home, "#7f8c8d")
        back_btn.pack(pady=15)


def main():
    root = tk.Tk()
    app = BusReservationGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()