"""
Admin Dashboard Application
Montenegro Ferry E-Ticket System
"""

import customtkinter as ctk
from tkinter import messagebox, Toplevel
from tkinter import ttk
from PIL import Image, ImageTk
import os
try:
    from shared_data_mysql import FerrySystem
    from db_config import TicketDB
    USE_MYSQL = True
except ImportError:
    from shared_data import FerrySystem
    USE_MYSQL = False
    print("MySQL not available, using JSON file storage")

# Set appearance
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("green")

class AdminApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("Montenegro Ferry - Admin Dashboard")
        self.geometry("1200x800")
        self.minsize(800, 600)  # Set minimum window size
        
        # Use shared FerrySystem (singleton)
        self.system = FerrySystem()
        
        # Configure grid for responsiveness
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # Colors
        self.green = "#00A83D"
        self.yellow = "#FFD700"
        
        self.show_login()
    
    def clear_window(self):
        for widget in self.winfo_children():
            widget.destroy()
    
    def show_login(self):
        self.clear_window()
        
        # Configure grid
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        main_frame = ctk.CTkFrame(self, fg_color="transparent")
        main_frame.grid(row=0, column=0, sticky="nsew", padx=50, pady=50)
        main_frame.grid_rowconfigure((0,1,2,3,4), weight=0)
        main_frame.grid_columnconfigure(0, weight=1)
        
        title = ctk.CTkLabel(main_frame, text="Admin Access", 
                            font=("Arial", 32, "bold"), text_color=self.green)
        title.grid(row=0, column=0, pady=50, sticky="ew")
        
        ctk.CTkLabel(main_frame, text="Password:", font=("Arial", 16, "bold")).grid(row=1, column=0, pady=10, sticky="ew")
        password_entry = ctk.CTkEntry(main_frame, height=45, font=("Arial", 14), show="*")
        password_entry.grid(row=2, column=0, pady=10, padx=50, sticky="ew")
        
        def check_password():
            password = password_entry.get()
            
            # Simple password check
            if password == "Admin1234":
                self.show_dashboard()
            else:
                messagebox.showerror("Error", "❌ Incorrect password!")
        
        login_btn = ctk.CTkButton(main_frame, text="Login", height=50,
                                 font=("Arial", 16, "bold"), fg_color=self.green,
                                 hover_color="#008030", command=check_password)
        login_btn.grid(row=3, column=0, pady=20, padx=50, sticky="ew")
        
        password_entry.bind('<Return>', lambda e: check_password())
    
    def show_dashboard(self):
        self.clear_window()
        
        # Reload data from database to get latest registrations
        print("Loading dashboard data...")
        if USE_MYSQL:
            self.system.load_from_database()
        else:
            self.system.load_from_file()
        
        print(f"Dashboard showing {len(self.system.travelers)} travelers")
        
        # Configure grid
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # Main container
        container = ctk.CTkFrame(self)
        container.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        container.grid_rowconfigure(2, weight=1)  # Table row expands
        container.grid_columnconfigure(0, weight=1)
        
        # Header
        header = ctk.CTkFrame(container, fg_color=self.green, height=60)
        header.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        header.grid_columnconfigure(1, weight=1)
        
        title = ctk.CTkLabel(header, text="Admin Dashboard", 
                            font=("Arial", 24, "bold"), text_color="white")
        title.grid(row=0, column=0, padx=20, pady=10, sticky="w")
        
        total_label = ctk.CTkLabel(header, text=f"Total Passengers: {len(self.system.travelers)}", 
                                  font=("Arial", 16), text_color="white")
        total_label.grid(row=0, column=2, padx=20, pady=10, sticky="e")
        
        # Controls frame
        controls = ctk.CTkFrame(container)
        controls.grid(row=1, column=0, sticky="ew", padx=10, pady=10)
        controls.grid_columnconfigure(0, weight=1)
        controls.grid_columnconfigure(1, weight=0)
        
        # Departure time
        left_controls = ctk.CTkFrame(controls, fg_color="transparent")
        left_controls.grid(row=0, column=0, sticky="w", padx=5)
        
        ctk.CTkLabel(left_controls, text="Fastcraft Departure Time:", 
                    font=("Arial", 14, "bold")).pack(side="left", padx=5)
        
        # Create time options list
        time_options = []
        for h in range(1, 12):
            time_options.append(f"{h:02d}:00 AM")
        time_options.append("12:00 PM")
        for h in range(1, 12):
            time_options.append(f"{h:02d}:00 PM")
        
        time_var = ctk.StringVar(value="Select Time")
        time_dropdown = ctk.CTkComboBox(left_controls, values=time_options, 
                                        variable=time_var, width=150, height=35,
                                        font=("Arial", 12))
        time_dropdown.pack(side="left", padx=5)
        
        dep_time_label = ctk.CTkLabel(left_controls, text="", font=("Arial", 14, "bold"), 
                                     text_color=self.green)
        dep_time_label.pack(side="left", padx=10)
        
        def set_time():
            time_val = time_var.get()
            if time_val and time_val != "Select Time":
                try:
                    # Convert 12-hour format to 24-hour format
                    time_parts = time_val.split()
                    time_str = time_parts[0]  # "01:00"
                    period = time_parts[1]     # "AM" or "PM"
                    
                    h, m = map(int, time_str.split(':'))
                    
                    # Convert to 24-hour format
                    if period == "AM":
                        if h == 12:
                            h = 0
                    else:  # PM
                        if h != 12:
                            h += 12
                    time_24 = f"{h:02d}:{m:02d}"
                    self.system.departure_time = time_24
                    if USE_MYSQL:
                        self.system.save_departure_time(time_24)
                    dep_time_label.configure(text=f"Departure: {time_val}")
                    messagebox.showinfo("Success", f"Departure time set to: {time_val}")
                    messagebox.showinfo("Success", f"Departure time set to: {time_val}")
                except Exception as e:
                    messagebox.showerror("Error", f"Invalid time format: {e}")
            else:
                messagebox.showwarning("Warning", "Please select a time")
        
        set_btn = ctk.CTkButton(left_controls, text="Set Time", width=100, height=35,
                               fg_color=self.green, command=set_time)
        set_btn.pack(side="left", padx=5)
        
        # Search
        right_controls = ctk.CTkFrame(controls, fg_color="transparent")
        right_controls.grid(row=0, column=1, sticky="e", padx=5)
        
        ctk.CTkLabel(right_controls, text="Search by ID:", 
                    font=("Arial", 14, "bold")).pack(side="left", padx=5)
        
        search_entry = ctk.CTkEntry(right_controls, width=150, height=35, 
                                   placeholder_text="Enter Traveler ID")
        search_entry.pack(side="left", padx=5)
        
        def search_traveler():
            search_id = search_entry.get()
            if not search_id:
                messagebox.showwarning("Warning", "Please enter a Traveler ID")
                return
            
            found = False
            for item in tree.get_children():
                values = tree.item(item)['values']
                if str(values[0]) == search_id:
                    tree.selection_set(item)
                    tree.see(item)
                    tree.focus(item)
                    found = True
                    break
            
            if not found:
                messagebox.showinfo("Not Found", f"Traveler ID {search_id} not found")
        
        def clear_search():
            search_entry.delete(0, 'end')
            if tree.selection():
                tree.selection_remove(tree.selection())
        
        search_btn = ctk.CTkButton(right_controls, text="Search", width=100, height=35,
                                  fg_color=self.green, command=search_traveler)
        search_btn.pack(side="left", padx=5)
        
        clear_btn = ctk.CTkButton(right_controls, text="Clear", width=100, height=35,
                                 fg_color="gray", command=clear_search)
        clear_btn.pack(side="left", padx=5)
        
        # Table frame
        table_frame = ctk.CTkFrame(container)
        table_frame.grid(row=2, column=0, sticky="nsew", padx=10, pady=10)
        
        # Create Treeview
        columns = ("ID", "Name", "Status", "Local", "PWD", "Destination", "Fare", "Verified")
        tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
        
        # Column headings
        for col in columns:
            tree.heading(col, text=col)
            if col == "Name":
                tree.column(col, width=150)
            elif col == "Destination":
                tree.column(col, width=100)
            else:
                tree.column(col, width=80)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        # Pack
        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Populate data
        for traveler in self.system.get_all_travelers():
            tree.insert("", "end", values=(
                traveler['traveler_id'],
                traveler['name'],
                traveler['status'].title(),
                "Yes" if traveler['is_local'] else "No",
                "Yes" if traveler['is_pwd'] else "No",
                traveler['destination'].title(),
                f"₱{traveler['fare']:.2f}",
                "✓ Verified" if traveler['is_paid'] else "Not Verified"
            ))
        
        # Action buttons
        action_frame = ctk.CTkFrame(container)
        action_frame.grid(row=3, column=0, sticky="ew", padx=10, pady=10)
        action_frame.grid_columnconfigure((0,1,2,3,4), weight=1)
        
        def verify():
            selection = tree.selection()
            if not selection:
                messagebox.showwarning("Warning", "Please select a traveler")
                return
            
            item = tree.item(selection[0])
            traveler_id = item['values'][0]
            
            if self.system.mark_as_paid(traveler_id, self.system.departure_time):
                messagebox.showinfo("Success", f"Traveler {traveler_id} verified!")
                self.show_dashboard()  # Refresh
        
        def view_qr():
            selection = tree.selection()
            if not selection:
                messagebox.showwarning("Warning", "Please select a traveler")
                return

            item = tree.item(selection[0])
            traveler_id = item['values'][0]

            found = False
            for t in self.system.travelers:
                if str(t.traveler_id) == str(traveler_id):
                    found = True
                    qr_window = Toplevel(self)
                    qr_window.title(f"Traveler {traveler_id} QR Code")
                    qr_window.geometry("600x800")
                    try:
                        if not t.qr_filename or not os.path.exists(t.qr_filename):
                            raise FileNotFoundError(f"QR file not found: {t.qr_filename}")
                        qr_img = Image.open(t.qr_filename)
                        qr_img = qr_img.resize((550, 750), Image.Resampling.LANCZOS)
                        qr_photo = ctk.CTkImage(light_image=qr_img, size=(550, 750))
                        label = ctk.CTkLabel(qr_window, image=qr_photo, text="")
                        label.image = qr_photo
                        label.pack(pady=20)
                    except Exception as e:
                        ctk.CTkLabel(qr_window, text=f"Error loading QR: {e}").pack()
                    break
            if not found:
                messagebox.showerror("Error", f"Traveler {traveler_id} not found in system.")
        
        mark_btn = ctk.CTkButton(action_frame, text="Verification", height=40,
                                fg_color=self.green, command=verify)
        mark_btn.grid(row=0, column=0, padx=5, sticky="ew")
        
        def delete_traveler():
            selection = tree.selection()
            if not selection:
                messagebox.showwarning("Warning", "Please select a traveler to delete")
                return
            
            item = tree.item(selection[0])
            traveler_id = item['values'][0]
            # Confirm deletion
            if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete Traveler {traveler_id}?"):
                # Delete from database
                if USE_MYSQL:
                    try:
                        TicketDB.delete_ticket(traveler_id)
                    except:
                        pass
                # Remove from local list
                self.system.travelers = [t for t in self.system.travelers if t.traveler_id != traveler_id]
                # Save to JSON file (always, for fallback)
                if not USE_MYSQL:
                    self.system.save_to_file()
                else:
                    # Also update JSON for backup
                    try:
                        self.system.save_to_file()
                    except:
                        pass
                messagebox.showinfo("Success", f"Traveler {traveler_id} deleted!")
                self.show_dashboard()  # Refresh
        
        delete_btn = ctk.CTkButton(action_frame, text="Delete", height=40,
                                   fg_color="#DC143C", hover_color="#B22222", command=delete_traveler)
        delete_btn.grid(row=0, column=1, padx=5, sticky="ew")
        
        view_btn = ctk.CTkButton(action_frame, text="View QR Code", height=40,
                                fg_color=self.yellow, text_color="black", command=view_qr)
        view_btn.grid(row=0, column=2, padx=5, sticky="ew")
        
        refresh_btn = ctk.CTkButton(action_frame, text="Refresh", height=40,
                                   fg_color="gray", command=self.show_dashboard)
        refresh_btn.grid(row=0, column=3, padx=5, sticky="ew")
        
        logout_btn = ctk.CTkButton(action_frame, text="Logout", height=40,
                                   fg_color="darkgray", command=self.show_login)
        logout_btn.grid(row=0, column=4, padx=5, sticky="ew")
        
        # Update departure time display if set
        if self.system.departure_time:
            dep_time_label.configure(text=f"Departure: {self.format_time_12hr(self.system.departure_time)}")
    
    def format_time_12hr(self, time_24):
        """Convert 24-hour time to 12-hour format with AM/PM"""
        try:
            h, m = map(int, time_24.split(':'))
            ampm = 'PM' if h >= 12 else 'AM'
            h12 = h % 12 or 12
            return f"{h12}:{m:02d} {ampm}"
        except:
            return time_24

if __name__ == "__main__":
    app = AdminApp()
    app.mainloop()
