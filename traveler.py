"""
Traveler Registration Application
Montenegro Ferry E-Ticket System
"""

import customtkinter as ctk
from tkinter import messagebox, Toplevel
from PIL import Image, ImageTk
try:
    from shared_data_mysql import FerrySystem
    USE_MYSQL = True
except ImportError:
    from shared_data import FerrySystem
    USE_MYSQL = False
    print("MySQL not available, using JSON file storage")

# Set appearance
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("green")

class TravelerApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("Montenegro Ferry - Traveler Registration")
        self.geometry("900x700")
        self.minsize(700, 600)  # Set minimum window size
        
        # Use shared FerrySystem (singleton)
        self.system = FerrySystem()
        
        # Configure grid for responsiveness
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # Colors
        self.green = "#00A83D"
        self.yellow = "#FFD700"
        
        self.show_welcome_screen()
    
    def clear_window(self):
        for widget in self.winfo_children():
            widget.destroy()
    
    def show_welcome_screen(self):
        self.clear_window()
        
        # Configure grid
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # Main frame
        main_frame = ctk.CTkFrame(self, fg_color="transparent")
        main_frame.grid(row=0, column=0, sticky="nsew", padx=50, pady=50)
        main_frame.grid_rowconfigure((0,1,2,3), weight=0)
        main_frame.grid_rowconfigure(4, weight=1)  # Spacer
        main_frame.grid_columnconfigure(0, weight=1)
        
        # Welcome message
        welcome_label = ctk.CTkLabel(main_frame, text="Welcome to", 
                                     font=("Arial", 28, "bold"), text_color="gray")
        welcome_label.grid(row=0, column=0, pady=(100, 10))
        
        # Title
        title = ctk.CTkLabel(main_frame, text="Montenegro Ferry E-Ticket System", 
                            font=("Arial", 40, "bold"), text_color=self.green)
        title.grid(row=1, column=0, pady=10)
        
        # Subtitle
        subtitle = ctk.CTkLabel(main_frame, text="Fast, Easy, and Secure Ticket Booking", 
                               font=("Arial", 18), text_color="gray")
        subtitle.grid(row=2, column=0, pady=20)
        
        # Register Now button (centered)
        register_btn = ctk.CTkButton(main_frame, text="Register Now", 
                                     height=60,
                                     font=("Arial", 22, "bold"), 
                                     fg_color=self.green,
                                     hover_color="#008030", 
                                     command=self.show_registration_form)
        register_btn.grid(row=3, column=0, pady=50, padx=100, sticky="ew")
    
    def show_registration_form(self):
        self.clear_window()
        
        # Configure grid
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # Scrollable frame
        scroll_frame = ctk.CTkScrollableFrame(self)
        scroll_frame.grid(row=0, column=0, sticky="nsew", padx=50, pady=20)
        scroll_frame.grid_columnconfigure(0, weight=1)
        
        # Title
        title = ctk.CTkLabel(scroll_frame, text="Traveler Registration", 
                            font=("Arial", 32, "bold"), text_color=self.green)
        title.grid(row=0, column=0, pady=20, sticky="ew")
        
        # Show departure time if set
        row_num = 1
        if self.system.departure_time:
            dep_label = ctk.CTkLabel(scroll_frame, text=f"Departure Time: {self.format_time_12hr(self.system.departure_time)}", 
                                    font=("Arial", 18, "bold"), text_color="black")
            dep_label.grid(row=row_num, column=0, pady=10, sticky="ew")
            row_num += 1
        
        # Name
        name_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        name_frame.grid(row=row_num, column=0, padx=20, pady=10, sticky="ew")
        name_frame.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(name_frame, text="Full Name:", font=("Arial", 16, "bold"), width=200).grid(row=0, column=0, padx=(0,10), sticky="w")
        name_entry = ctk.CTkEntry(name_frame, height=40, font=("Arial", 14))
        name_entry.grid(row=0, column=1, sticky="ew")
        row_num += 1
        
        # Status
        status_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        status_frame.grid(row=row_num, column=0, padx=20, pady=10, sticky="ew")
        status_frame.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(status_frame, text="Status:", font=("Arial", 16, "bold"), width=200).grid(row=0, column=0, padx=(0,10), sticky="w")
        status_var = ctk.StringVar(value="Select Status")
        status_menu = ctk.CTkOptionMenu(status_frame, values=["Infant", "Child", "Student", "Regular", "Senior"],
                                       variable=status_var, height=40, font=("Arial", 14),
                                       fg_color=self.green, button_color=self.green)
        status_menu.grid(row=0, column=1, sticky="ew")
        row_num += 1
        
        # Local
        local_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        local_frame.grid(row=row_num, column=0, padx=20, pady=10, sticky="ew")
        local_frame.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(local_frame, text="Local:", font=("Arial", 16, "bold"), width=200).grid(row=0, column=0, padx=(0,10), sticky="w")
        local_var = ctk.StringVar(value="Select Option")
        local_menu = ctk.CTkOptionMenu(local_frame, values=["Yes", "No"],
                                      variable=local_var, height=40, font=("Arial", 14),
                                      fg_color=self.green, button_color=self.green)
        local_menu.grid(row=0, column=1, sticky="ew")
        row_num += 1
        
        # Destination
        dest_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        dest_frame.grid(row=row_num, column=0, padx=20, pady=10, sticky="ew")
        dest_frame.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(dest_frame, text="Destination:", font=("Arial", 16, "bold"), width=200).grid(row=0, column=0, padx=(0,10), sticky="w")
        dest_var = ctk.StringVar(value="Select Destination")
        dest_menu = ctk.CTkOptionMenu(dest_frame, values=["Tingloy", "Mabini"],
                                     variable=dest_var, height=40, font=("Arial", 14),
                                     fg_color=self.green, button_color=self.green)
        dest_menu.grid(row=0, column=1, sticky="ew")
        row_num += 1
        
        # PWD
        pwd_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        pwd_frame.grid(row=row_num, column=0, padx=20, pady=10, sticky="ew")
        pwd_frame.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(pwd_frame, text="PWD (Person with Disability):", font=("Arial", 16, "bold"), width=200).grid(row=0, column=0, padx=(0,10), sticky="w")
        pwd_var = ctk.StringVar(value="No")
        pwd_radio_frame = ctk.CTkFrame(pwd_frame, fg_color="transparent")
        pwd_radio_frame.grid(row=0, column=1, sticky="w")
        
        ctk.CTkRadioButton(pwd_radio_frame, text="Yes", variable=pwd_var, value="Yes", 
                          font=("Arial", 14)).pack(side="left", padx=10)
        ctk.CTkRadioButton(pwd_radio_frame, text="No", variable=pwd_var, value="No", 
                          font=("Arial", 14)).pack(side="left", padx=10)
        row_num += 1
        
        # Submit button
        def submit_traveler():
            name = name_entry.get()
            status = status_var.get()
            is_local = local_var.get() == "Yes"
            destination = dest_var.get()
            is_pwd = pwd_var.get() == "Yes"
            
            if not name or status == "Select Status" or local_var.get() == "Select Option" or dest_var.get() == "Select Destination":
                messagebox.showerror("Error", "Please fill in all fields!")
                return
            
            traveler_id, qr_filename = self.system.register_traveler(name, status, is_local, destination, is_pwd, self.system.departure_time)
            self.show_qr_page(traveler_id, qr_filename)
        
        submit_btn = ctk.CTkButton(scroll_frame, text="Submit & Generate QR", height=50,
                                  font=("Arial", 16, "bold"), fg_color=self.green,
                                  hover_color="#008030", command=submit_traveler)
        submit_btn.grid(row=row_num, column=0, pady=30, padx=50, sticky="ew")
        row_num += 1
        
        # New Registration button
        new_btn = ctk.CTkButton(scroll_frame, text="New Registration", height=40,
                                font=("Arial", 14), fg_color="gray", hover_color="darkgray",
                                command=self.show_registration_form)
        new_btn.grid(row=row_num, column=0, pady=5, padx=50, sticky="ew")
    
    def show_qr_page(self, traveler_id, qr_filename):
        self.clear_window()
        
        # Configure grid
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        main_frame = ctk.CTkFrame(self, fg_color="transparent")
        main_frame.grid(row=0, column=0, sticky="nsew", padx=50, pady=50)
        main_frame.grid_rowconfigure((0,1,2,3), weight=0)
        main_frame.grid_columnconfigure(0, weight=1)
        
        title = ctk.CTkLabel(main_frame, text="QR Code Generated!", 
                            font=("Arial", 28, "bold"), text_color=self.green)
        title.grid(row=0, column=0, pady=20)
        
        id_label = ctk.CTkLabel(main_frame, text=f"Traveler ID: {traveler_id}", 
                               font=("Arial", 20))
        id_label.grid(row=1, column=0, pady=10)
        
        # Display QR code
        try:
            qr_image = Image.open(qr_filename)
            qr_photo = ctk.CTkImage(light_image=qr_image, size=(300, 300))
            
            qr_label = ctk.CTkLabel(main_frame, image=qr_photo, text="")
            qr_label.image = qr_photo
            qr_label.grid(row=2, column=0, pady=20)
        except:
            ctk.CTkLabel(main_frame, text="QR Code saved successfully!", 
                        font=("Arial", 16)).grid(row=2, column=0, pady=20)
        
        # Buttons
        btn_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        btn_frame.grid(row=3, column=0, pady=20, sticky="ew")
        btn_frame.grid_columnconfigure((0,1), weight=1)
        
        def view_full_qr():
            qr_window = Toplevel(self)
            qr_window.title(f"Traveler {traveler_id} QR Code")
            qr_window.geometry("600x800")
            
            full_qr = Image.open(qr_filename)
            full_photo = ctk.CTkImage(light_image=full_qr, size=(550, 750))
            
            label = ctk.CTkLabel(qr_window, image=full_photo, text="")
            label.image = full_photo
            label.pack(pady=20)
        
        view_btn = ctk.CTkButton(btn_frame, text="View Full QR", height=40,
                                font=("Arial", 14), fg_color=self.green,
                                command=view_full_qr)
        view_btn.grid(row=0, column=0, padx=10, sticky="ew")
        
        back_btn = ctk.CTkButton(btn_frame, text="New Registration", height=40,
                                font=("Arial", 14), fg_color="gray",
                                command=self.show_registration_form)
        back_btn.grid(row=0, column=1, padx=10, sticky="ew")
    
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
    app = TravelerApp()
    app.mainloop()
