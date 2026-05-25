

import ctypes
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass

import tkinter as tk
from tkinter import ttk, messagebox
import joblib
import numpy as np
import pandas as pd
import os
from PIL import Image, ImageTk

# ── Load saved model & encoders ─────────────────────────────
try:
    best_model  = joblib.load("best_model.pkl")
    le_location = joblib.load("le_location.pkl")
    le_type     = joblib.load("le_type.pkl")
    MODEL_LOADED = True
except FileNotFoundError:
    MODEL_LOADED = False

# ── All available locations ──────────────────────────────────
LOCATIONS = [
    'Airport Green Garden - Block A, Airport Green Garden, Kashmir Highway, Islamabad, Islamabad Capital',
    'Al-Ghurair Giga, DHA Defence Phase 2, DHA Defence, Islamabad, Islamabad Capital',
    'Askari Heights 5, DHA Defence Phase 5, DHA Defence, Islamabad, Islamabad Capital',
    'Askari Tower 4, DHA Defence Phase 5, DHA Defence, Islamabad, Islamabad Capital',
    'B-17, Islamabad, Islamabad Capital',
    'Bahria Enclave - Sector A, Bahria Enclave, Bahria Town, Islamabad, Islamabad Capital',
    'Bahria Enclave - Sector B1, Bahria Enclave, Bahria Town, Islamabad, Islamabad Capital',
    'Bahria Enclave - Sector C, Bahria Enclave, Bahria Town, Islamabad, Islamabad Capital',
    'Bahria Enclave - Sector C1, Bahria Enclave, Bahria Town, Islamabad, Islamabad Capital',
    'Bahria Enclave - Sector C2, Bahria Enclave, Bahria Town, Islamabad, Islamabad Capital',
    'Bahria Enclave - Sector H, Bahria Enclave, Bahria Town, Islamabad, Islamabad Capital',
    'Bahria Enclave - Sector I, Bahria Enclave, Bahria Town, Islamabad, Islamabad Capital',
    'Bahria Enclave - Sector J, Bahria Enclave, Bahria Town, Islamabad, Islamabad Capital',
    'Bahria Enclave - Sector M, Bahria Enclave, Bahria Town, Islamabad, Islamabad Capital',
    'Bahria Enclave - Sector N, Bahria Enclave, Bahria Town, Islamabad, Islamabad Capital',
    'Bahria Enclave, Bahria Town, Islamabad, Islamabad Capital',
    'Bahria Town, Islamabad, Islamabad Capital',
    'Bani Gala, Islamabad, Islamabad Capital',
    'Bhara kahu, Islamabad, Islamabad Capital',
    'Canary Residency, Faisal Hills, Islamabad, Islamabad Capital',
    'Capital Residencia, Margalla Hills-2, E-11, Islamabad, Islamabad Capital',
    'Cube Apartments, Bahria Enclave, Bahria Town, Islamabad, Islamabad Capital',
    'D-12, Islamabad, Islamabad Capital',
    'D-12/1, D-12, Islamabad, Islamabad Capital',
    'D-12/3, D-12, Islamabad, Islamabad Capital',
    'D-12/4, D-12, Islamabad, Islamabad Capital',
    'D-17, Islamabad, Islamabad Capital',
    'DHA Defence Phase 1, DHA Defence, Islamabad, Islamabad Capital',
    'DHA Defence Phase 2, DHA Defence, Islamabad, Islamabad Capital',
    'DHA Defence Phase 3, DHA Defence, Islamabad, Islamabad Capital',
    'DHA Defence Phase 5, DHA Defence, Islamabad, Islamabad Capital',
    'DHA Defence Phase 7, DHA Defence, Islamabad, Islamabad Capital',
    'DHA Phase 2 - Sector A, DHA Defence Phase 2, DHA Defence, Islamabad, Islamabad Capital',
    'DHA Phase 2 - Sector B, DHA Defence Phase 2, DHA Defence, Islamabad, Islamabad Capital',
    'DHA Phase 2 - Sector F, DHA Defence Phase 2, DHA Defence, Islamabad, Islamabad Capital',
    'DHA Phase 2 - Sector H, DHA Defence Phase 2, DHA Defence, Islamabad, Islamabad Capital',
    'DHA Phase 2 - Sector J, DHA Defence Phase 2, DHA Defence, Islamabad, Islamabad Capital',
    'DHA Phase 5 - Sector C, DHA Defence Phase 5, DHA Defence, Islamabad, Islamabad Capital',
    'DHA Phase 5 - Sector F, DHA Defence Phase 5, DHA Defence, Islamabad, Islamabad Capital',
    'DHA Phase 5 - Sector J, DHA Defence Phase 5, DHA Defence, Islamabad, Islamabad Capital',
    'DHA Valley - Lilly Sector, DHA Valley, DHA Defence, Islamabad, Islamabad Capital',
    'DHA Valley - Oleander Sector, DHA Valley, DHA Defence, Islamabad, Islamabad Capital',
    'E-11, Islamabad, Islamabad Capital',
    'E-11/2, E-11, Islamabad, Islamabad Capital',
    'E-11/3, E-11, Islamabad, Islamabad Capital',
    'E-11/4, E-11, Islamabad, Islamabad Capital',
    'E-17, Islamabad, Islamabad Capital',
    'Eighteen, Kashmir Highway, Islamabad, Islamabad Capital',
    'F-10, Islamabad, Islamabad Capital',
    'F-10/3, F-10, Islamabad, Islamabad Capital',
    'F-11 Markaz, F-11, Islamabad, Islamabad Capital',
    'F-11, Islamabad, Islamabad Capital',
    'F-11/1, F-11, Islamabad, Islamabad Capital',
    'F-11/2, F-11, Islamabad, Islamabad Capital',
    'F-11/3, F-11, Islamabad, Islamabad Capital',
    'F-17, Islamabad, Islamabad Capital',
    'F-6, Islamabad, Islamabad Capital',
    'F-7, Islamabad, Islamabad Capital',
    'F-8, Islamabad, Islamabad Capital',
    'F-8/3, F-8, Islamabad, Islamabad Capital',
    'Faisal Hills, Islamabad, Islamabad Capital',
    'Faisal Town - F-18, Islamabad, Islamabad Capital',
    'Faisal Town Phase 1 - Block A, Faisal Town Phase 1, Faisal Town - F-18, Islamabad, Islamabad Capital',
    'Faisal Town Phase 1 - Block C, Faisal Town Phase 1, Faisal Town - F-18, Islamabad, Islamabad Capital',
    'G-10, Islamabad, Islamabad Capital',
    'G-10/1, G-10, Islamabad, Islamabad Capital',
    'G-10/2, G-10, Islamabad, Islamabad Capital',
    'G-10/4, G-10, Islamabad, Islamabad Capital',
    'G-11, Islamabad, Islamabad Capital',
    'G-11/2, G-11, Islamabad, Islamabad Capital',
    'G-11/3, G-11, Islamabad, Islamabad Capital',
    'G-13, Islamabad, Islamabad Capital',
    'G-13/1, G-13, Islamabad, Islamabad Capital',
    'G-13/2, G-13, Islamabad, Islamabad Capital',
    'G-13/4, G-13, Islamabad, Islamabad Capital',
    'G-14/3, G-14, Islamabad, Islamabad Capital',
    'G-14/4, G-14, Islamabad, Islamabad Capital',
    'G-15, Islamabad, Islamabad Capital',
    'G-16, Islamabad, Islamabad Capital',
    'G-16/4, G-16, Islamabad, Islamabad Capital',
    'G-9, Islamabad, Islamabad Capital',
    'G-9/4, G-9, Islamabad, Islamabad Capital',
    'Gulberg Greens - Block B, Gulberg Greens, Gulberg, Islamabad, Islamabad Capital',
    'Gulberg Greens - Block C, Gulberg Greens, Gulberg, Islamabad, Islamabad Capital',
    'Gulberg Greens, Gulberg, Islamabad, Islamabad Capital',
    'Gulberg Residencia - Block A, Gulberg Residencia, Gulberg, Islamabad, Islamabad Capital',
    'Gulberg Residencia - Block F, Gulberg Residencia, Gulberg, Islamabad, Islamabad Capital',
    'Gulberg Residencia - Block I, Gulberg Residencia, Gulberg, Islamabad, Islamabad Capital',
    'Gulberg Residencia - Block J, Gulberg Residencia, Gulberg, Islamabad, Islamabad Capital',
    'Gulberg Residencia - Block L, Gulberg Residencia, Gulberg, Islamabad, Islamabad Capital',
    'I-10, Islamabad, Islamabad Capital',
    'I-10/2, I-10, Islamabad, Islamabad Capital',
    'I-11, Islamabad, Islamabad Capital',
    'Jinnah Gardens Phase 1, Jinnah Gardens, FECHS, Islamabad, Islamabad Capital',
    'Jinnah Gardens, FECHS, Islamabad, Islamabad Capital',
    'MPCHS - Block B, MPCHS - Multi Gardens, B-17, Islamabad, Islamabad Capital',
    'MPCHS - Block C, MPCHS - Multi Gardens, B-17, Islamabad, Islamabad Capital',
    'MPCHS - Block E, MPCHS - Multi Gardens, B-17, Islamabad, Islamabad Capital',
    'MPCHS - Block F, MPCHS - Multi Gardens, B-17, Islamabad, Islamabad Capital',
    'MPCHS - Multi Gardens, B-17, Islamabad, Islamabad Capital',
    'Mumtaz City, Islamabad, Islamabad Capital',
    'Park View City - Downtown Block, Park View City, Islamabad, Islamabad Capital',
    'Park View City - Overseas Block, Park View City, Islamabad, Islamabad Capital',
    'Silver Oaks Apartments, F-10, Islamabad, Islamabad Capital',
    'Soan Garden - Block F, Soan Garden, Islamabad, Islamabad Capital',
    'Soan Garden - Block H, Soan Garden, Islamabad, Islamabad Capital',
    'Soan Garden, Islamabad, Islamabad Capital',
    'The Centaurus, F-8, Islamabad, Islamabad Capital',
    'Top City 1 - Block A, Top City 1, Islamabad, Islamabad Capital',
    'Top City 1 - Block B, Top City 1, Islamabad, Islamabad Capital',
    'Top City 1 - Block D, Top City 1, Islamabad, Islamabad Capital',
    'Top City 1, Islamabad, Islamabad Capital',
    'Zarkon Heights, G-15, Islamabad, Islamabad Capital',
]

PROPERTY_TYPES = ['House', 'Flat', 'Farm House']

# ── Prediction Logic ─────────────────────────────────────────
def predict_price(area_marla, bedrooms, bathrooms, location, property_type):
    area_sqft = area_marla * 272.25

    if location in le_location.classes_:
        loc_encoded = le_location.transform([location])[0]
    else:
        loc_encoded = int(np.median(range(len(le_location.classes_))))

    if property_type in le_type.classes_:
        type_encoded = le_type.transform([property_type])[0]
    else:
        type_encoded = 0

    input_data = pd.DataFrame([{
        'area_sqft':             area_sqft,
        'bedrooms':              bedrooms,
        'bathrooms':             bathrooms,
        'location_encoded':      loc_encoded,
        'property_type_encoded': type_encoded,
    }])

    predicted_pkr = best_model.predict(input_data)[0]

    if predicted_pkr >= 1e9:
        return predicted_pkr, f"PKR {predicted_pkr/1e9:.2f} Arab"
    elif predicted_pkr >= 1e7:
        return predicted_pkr, f"PKR {predicted_pkr/1e7:.2f} Crore"
    else:
        return predicted_pkr, f"PKR {predicted_pkr/1e5:.2f} Lakh"


class AnimatedGIF(tk.Label):
    def __init__(self, master, path, delay=100, size=(180, 180), **kwargs):
        self.img = Image.open(path)
        self.frames = []
        try:
            for i in range(150):
                self.img.seek(i)
                frame = self.img.copy().convert("RGBA")
                frame.thumbnail(size, Image.Resampling.LANCZOS)
                self.frames.append(ImageTk.PhotoImage(frame))
        except EOFError:
            pass
        super().__init__(master, image=self.frames[0], **kwargs)
        self.delay = delay
        self.idx = 0
        self.after(self.delay, self.update_frame)

    def update_frame(self):
        if len(self.frames) > 1:
            self.idx = (self.idx + 1) % len(self.frames)
            self.configure(image=self.frames[self.idx])
            self.after(self.delay, self.update_frame)

# ── Main GUI Class ───────────────────────────────────────────
class HousePriceApp:
    def __init__(self, root):
        self.root = root
        self.root.title('"Sir G Ek Number Plot Hai" Predictor')
        self.root.geometry("950x700")
        self.root.resizable(True, True)
        
        # Sleek Modern Tech Color Palette
        self.BG             = "#0F172A"  # Deep Slate / Midnight Blue
        self.CARD           = "#1E293B"  # Elevated Dark Gray
        self.ACCENT         = "#06B6D4"  # Electric Cyan
        self.ACCENT_HOVER   = "#0891B2"  # Darker Cyan for hover
        self.ACCENT2        = "#38BDF8"  # Light Blue
        self.TEXT           = "#F8FAFC"  # Crisp White
        self.SUBTEXT        = "#94A3B8"  # Muted Gray
        self.SUCCESS        = "#10B981"  # Emerald Green for price
        self.INPUT_BG       = "#0F172A"  # Dark background for inputs
        self.BORDER         = "#334155"  # Subtle border

        self.root.configure(bg=self.BG)
        self._build_ui()

    def _build_ui(self):
        # ── Header ──
        header = tk.Frame(self.root, bg=self.BG, height=80)
        header.pack(fill="x", padx=25, pady=(20, 0))

        tk.Label(
            header,
            text='"Sir G Ek Number Plot Hai" Predictor',
            font=("Segoe UI", 24, "bold"),
            bg=self.BG, fg=self.TEXT,
            anchor="w"
        ).pack(side="left")

        tk.Label(
            header,
            text="CDA Approved!",
            font=("Segoe UI", 12, "bold"),
            bg=self.BG, fg=self.SUCCESS,
            anchor="e"
        ).pack(side="right", fill="y", pady=(10, 0))

        # ── Main Layout Container ──
        main_container = tk.Frame(self.root, bg=self.BG)
        main_container.pack(fill="both", expand=True, padx=20, pady=(15, 20))

        # Dynamic resizing weights
        main_container.columnconfigure(0, weight=6)
        main_container.columnconfigure(1, weight=4)
        main_container.rowconfigure(0, weight=1)

        # ── Left Card (Property Details) ──
        left_card = tk.Frame(
            main_container, bg=self.CARD, bd=0,
            highlightbackground=self.BORDER, highlightthickness=1,
            padx=30, pady=25
        )
        left_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        tk.Label(
            left_card,
            text="PROPERTY PARAMETERS",
            font=("Segoe UI", 13, "bold"),
            bg=self.CARD, fg=self.ACCENT
        ).grid(row=0, column=0, columnspan=2, pady=(0, 20), sticky="w")
        
        # Helper configuration for grid columns inside left_card
        left_card.columnconfigure(1, weight=1)

        # ── Input fields ──
        self._make_label(left_card, "📐 Area (Marla):", 1)
        self.area_var = tk.DoubleVar(value=10.0)
        area_frame = tk.Frame(left_card, bg=self.CARD)
        area_frame.grid(row=1, column=1, sticky="ew", padx=(10, 0), pady=10)
        self.area_slider = tk.Scale(
            area_frame, from_=1, to=100, resolution=0.5,
            orient="horizontal", variable=self.area_var,
            bg=self.CARD, fg=self.TEXT, highlightthickness=0,
            troughcolor=self.INPUT_BG, activebackground=self.ACCENT,
            command=self._update_area_label,
            sliderlength=15, width=8, relief="flat"
        )
        self.area_slider.pack(side="left", fill="x", expand=True)
        self.area_label = tk.Label(
            area_frame, text="10.0 Marla",
            font=("Segoe UI", 10, "bold"),
            bg=self.CARD, fg=self.TEXT, width=10
        )
        self.area_label.pack(side="right", padx=5)

        self._make_label(left_card, "🛏 Bedrooms:", 2)
        self.bed_var = tk.IntVar(value=4)
        bed_frame = tk.Frame(left_card, bg=self.CARD)
        bed_frame.grid(row=2, column=1, sticky="ew", padx=(10, 0), pady=10)
        for i in range(1, 11):
            rb = tk.Radiobutton(
                bed_frame, text=str(i), variable=self.bed_var, value=i,
                bg=self.CARD, fg=self.TEXT, selectcolor=self.INPUT_BG,
                activebackground=self.CARD, activeforeground=self.ACCENT,
                font=("Segoe UI Semibold", 9), cursor="hand2"
            )
            rb.pack(side="left", padx=2)

        self._make_label(left_card, "🚿 Bathrooms:", 3)
        self.bath_var = tk.IntVar(value=4)
        bath_frame = tk.Frame(left_card, bg=self.CARD)
        bath_frame.grid(row=3, column=1, sticky="ew", padx=(10, 0), pady=10)
        for i in range(1, 8):
            rb = tk.Radiobutton(
                bath_frame, text=str(i), variable=self.bath_var, value=i,
                bg=self.CARD, fg=self.TEXT, selectcolor=self.INPUT_BG,
                activebackground=self.CARD, activeforeground=self.ACCENT,
                font=("Segoe UI Semibold", 9), cursor="hand2"
            )
            rb.pack(side="left", padx=2)

        self._make_label(left_card, "🏡 Property Type:", 4)
        self.type_var = tk.StringVar(value="House")
        type_frame = tk.Frame(left_card, bg=self.CARD)
        type_frame.grid(row=4, column=1, sticky="ew", padx=(10, 0), pady=10)
        for pt in PROPERTY_TYPES:
            rb = tk.Radiobutton(
                type_frame, text=pt, variable=self.type_var, value=pt,
                bg=self.CARD, fg=self.TEXT, selectcolor=self.INPUT_BG,
                activebackground=self.CARD, activeforeground=self.ACCENT,
                font=("Segoe UI Semibold", 10), cursor="hand2"
            )
            rb.pack(side="left", padx=8)

        self._make_label(left_card, "📍 Location:", 5)
        self.loc_var = tk.StringVar()
        loc_combo = ttk.Combobox(
            left_card, textvariable=self.loc_var,
            values=LOCATIONS,
            font=("Segoe UI Semibold", 10), state="readonly"
        )
        loc_combo.grid(row=5, column=1, sticky="ew", padx=(10, 0), pady=10)
        loc_combo.set(LOCATIONS[28])  # DHA Phase 2 default

        # style combobox
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TCombobox",
                        fieldbackground=self.INPUT_BG,
                        background=self.INPUT_BG,
                        foreground=self.TEXT,
                        selectbackground=self.ACCENT,
                        selectforeground=self.BG,
                        arrowcolor=self.TEXT,
                        lightcolor=self.BORDER,
                        bordercolor=self.BORDER,
                        darkcolor=self.BORDER)
        style.map("TCombobox",
                  fieldbackground=[("readonly", self.INPUT_BG)],
                  foreground=[("readonly", self.TEXT)])

        def on_loc_selected(event):
            loc = self.loc_var.get().split(',')[0]
            self.bubble_var.set(f"SYSTEM: Target location set to {loc}.")
        loc_combo.bind("<<ComboboxSelected>>", on_loc_selected)

        # ── Predict Button ──
        btn = tk.Button(
            left_card,
            text="INITIALIZE PREDICTION",
            font=("Segoe UI", 12, "bold"),
            bg=self.ACCENT, fg=self.BG,
            activebackground=self.ACCENT_HOVER,
            activeforeground=self.BG,
            relief="flat", cursor="hand2",
            padx=20, pady=12, bd=0,
            command=self._predict
        )
        btn.grid(row=6, column=0, columnspan=2, pady=(35, 10), sticky="ew")

        # Hover effects for button
        def on_enter(e):
            btn.config(bg=self.ACCENT_HOVER)
        def on_leave(e):
            btn.config(bg=self.ACCENT)
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)

        # Three Funny Cats on left bottom
        cats_frame = tk.Frame(left_card, bg=self.CARD)
        cats_frame.grid(row=7, column=0, columnspan=2, pady=(15, 0))

        if os.path.exists("cat_funny.gif"):
            try:
                self.cat1 = AnimatedGIF(cats_frame, "cat_funny.gif", delay=80, size=(170, 170), bg=self.CARD)
                self.cat1.pack(side="left", padx=8)
            except: pass

        if os.path.exists("funny cat GIF.gif"):
            try:
                self.cat2 = AnimatedGIF(cats_frame, "funny cat GIF.gif", delay=80, size=(210, 210), bg=self.CARD)
                self.cat2.pack(side="left", padx=8)
            except: pass

        if os.path.exists("cat_funny2.gif"):
            try:
                self.cat3 = AnimatedGIF(cats_frame, "cat_funny2.gif", delay=80, size=(170, 170), bg=self.CARD)
                self.cat3.pack(side="left", padx=8)
            except: pass

        # ── Right Card (Image & Result Sidebar) ──
        right_card = tk.Frame(
            main_container, bg=self.CARD, bd=0,
            highlightbackground=self.BORDER, highlightthickness=1,
            padx=25, pady=25
        )
        right_card.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        tk.Label(
            right_card,
            text="ANALYSIS RESULTS",
            font=("Segoe UI", 13, "bold"),
            bg=self.CARD, fg=self.ACCENT
        ).pack(anchor="w", pady=(0, 20))

        # Premium architectural image container
        self.mascot_img = None
        if os.path.exists("modern_house.png"):
            try:
                img = Image.open("modern_house.png")
                # Maintain aspect ratio for sleekness
                img.thumbnail((350, 350), Image.Resampling.LANCZOS)
                self.mascot_img = ImageTk.PhotoImage(img)
            except Exception as e:
                print("Error loading image:", e)

        if self.mascot_img:
            self.mascot_label = tk.Label(right_card, image=self.mascot_img, bg=self.CARD, bd=1, relief="solid")
            self.mascot_label.pack(pady=(0, 20))

        # Status text container
        bubble_frame = tk.Frame(right_card, bg=self.CARD)
        bubble_frame.pack(fill="x", pady=(0, 20))

        self.bubble_var = tk.StringVar(value="SYSTEM: Awaiting input parameters...")
        self.bubble_label = tk.Label(
            bubble_frame, textvariable=self.bubble_var,
            font=("Consolas", 9),
            bg=self.INPUT_BG, fg=self.ACCENT2,
            wraplength=300, justify="left",
            padx=15, pady=12, bd=1, relief="solid", highlightbackground=self.BORDER, highlightthickness=1
        )
        self.bubble_label.pack(fill="x", expand=True)

        # Result Box
        result_box = tk.Frame(
            right_card, bg=self.BG,
            highlightbackground=self.BORDER, highlightthickness=1,
            padx=20, pady=20
        )
        result_box.pack(fill="both", expand=True, pady=(5, 0))

        tk.Label(
            result_box,
            text="ESTIMATED VALUATION",
            font=("Segoe UI", 10, "bold"),
            bg=self.BG, fg=self.SUBTEXT
        ).pack(pady=(0, 5))

        self.result_var = tk.StringVar(value="—")
        self.result_label = tk.Label(
            result_box,
            textvariable=self.result_var,
            font=("Segoe UI Light", 26),
            bg=self.BG, fg=self.SUCCESS
        )
        self.result_label.pack()

        self.detail_var = tk.StringVar(value="Please execute prediction model")
        self.detail_label = tk.Label(
            result_box,
            textvariable=self.detail_var,
            font=("Segoe UI", 9),
            bg=self.BG, fg=self.SUBTEXT,
            wraplength=300
        )
        self.detail_label.pack(pady=(10, 0))

        # ── Footer ──
        tk.Label(
            self.root,
            text="BS(AI) 4th Semester · Machine Learning Lab · COMSATS University Islamabad",
            font=("Segoe UI", 8),
            bg=self.BG, fg=self.BORDER
        ).pack(side="bottom", pady=(0, 10))

    def _make_label(self, parent, text, row):
        tk.Label(
            parent, text=text,
            font=("Segoe UI Semibold", 10),
            bg=self.CARD, fg=self.TEXT,
            anchor="w"
        ).grid(row=row, column=0, sticky="w", pady=10)

    def _update_area_label(self, val):
        self.area_label.config(text=f"{float(val):.1f} Marla")
        val_f = float(val)
        if val_f > 40:
            self.bubble_var.set(f"SYSTEM: {val_f:.1f} Marla selected. High valuation anticipated.")
        else:
            self.bubble_var.set(f"SYSTEM: {val_f:.1f} Marla selected.")

    def _animate_bubble_text(self, text, index=0):
        if index == 0:
            self.bubble_var.set("")
        if index < len(text):
            self.bubble_var.set(self.bubble_var.get() + text[index])
            self.root.after(10, lambda: self._animate_bubble_text(text, index + 1))

    def _predict(self):
        if not MODEL_LOADED:
            messagebox.showerror(
                "Model Not Found",
                "Could not find best_model.pkl!\n"
                "Make sure the model files are in the same folder."
            )
            return

        try:
            area      = self.area_var.get()
            bedrooms  = self.bed_var.get()
            bathrooms = self.bath_var.get()
            prop_type = self.type_var.get()
            location  = self.loc_var.get()

            if not location:
                messagebox.showwarning("Missing Input", "Please select a location!")
                return

            pkr_val, formatted = predict_price(
                area, bedrooms, bathrooms, location, prop_type
            )

            self.result_var.set(formatted)
            self.detail_var.set(
                f"{area} Marla · {bedrooms} Bed · {bathrooms} Bath\n"
                f"{prop_type} · {location.split(',')[0]}"
            )
            
            # Select custom status update based on predicted details
            short_loc = location.split(',')[0]
            msg = f"> MODEL EXECUTED SUCCESSFULLY.\n> LOCATION: {short_loc.upper()}.\n> COMPUTED VALUATION: {formatted}."
            
            # Trigger text typing animation
            self._animate_bubble_text(msg)

        except Exception as e:
            messagebox.showerror("Prediction Error", str(e))


# ── Run App ──────────────────────────────────────────────────
if __name__ == "__main__":
    if not MODEL_LOADED:
        print("❌ Model files not found!")
        print("   Make sure these files are in the same folder:")
        print("   → best_model.pkl")
        print("   → le_location.pkl")
        print("   → le_type.pkl")
        print("\n   Run your Colab notebook first to generate these files.")
    else:
        root = tk.Tk()
        app  = HousePriceApp(root)
        root.mainloop()
