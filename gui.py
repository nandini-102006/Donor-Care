import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime

DB_NAME = "care_blood_donor.db"

RED = "#B71C1C"
DARK = "#252A34"
BG = "#F4F6F9"
WHITE = "#FFFFFF"


# DATABASE
def connect_db():
    return sqlite3.connect(DB_NAME)


def create_table():
    conn = connect_db()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS donors (
            donor_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            gender TEXT,
            blood_group TEXT NOT NULL,
            phone TEXT NOT NULL,
            city TEXT,
            last_donation TEXT,
            availability TEXT DEFAULT 'Available'
        )
    """)

    # Add availability column if an older database is being used.
    cur.execute("PRAGMA table_info(donors)")
    columns = [column[1] for column in cur.fetchall()]

    if "availability" not in columns:
        cur.execute("""
            ALTER TABLE donors
            ADD COLUMN availability TEXT DEFAULT 'Available'
        """)

    conn.commit()
    conn.close()


# MAIN APPLICATION
class BloodDonorSystem:

    def __init__(self, root):
        self.root = root
        self.root.title("Donor Care - Blood Donor Management System")
        self.root.geometry("1150x720")
        self.root.minsize(950, 620)
        self.root.configure(bg=BG)

        self.selected_id = None
        self.entries = {}

        self.sidebar()
        self.header()
        self.dashboard_page()

    # SIDEBAR
    def sidebar(self):
        side = tk.Frame(self.root, bg=DARK, width=220)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)

        tk.Label(
            side,
            text="DONOR CARE\nBLOOD DONOR SYSTEM",
            bg=DARK,
            fg=WHITE,
            font=("Arial", 15, "bold"),
            pady=25
        ).pack()

        buttons = [
            ("Dashboard", self.dashboard_page),
            ("Add Donor", self.add_page),
            ("View All Donors", self.view_page),
            ("Search Donor", self.search_page),
            ("Update Donor", self.update_page),
            ("Delete Donor", self.delete_page),
            ("Available Donors", self.available_page),
            ("Unavailable Donors", self.unavailable_page),
            ("Blood Group Statistics", self.statistics_page)
        ]

        for name, command in buttons:
            tk.Button(
                side,
                text=name,
                command=command,
                bg=DARK,
                fg=WHITE,
                activebackground=RED,
                activeforeground=WHITE,
                font=("Arial", 10, "bold"),
                relief="flat",
                anchor="w",
                padx=20,
                pady=12
            ).pack(fill="x")

    # HEADER
    def header(self):
        header = tk.Frame(self.root, bg=RED, height=65)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="DONOR CARE - BLOOD DONOR MANAGEMENT SYSTEM",
            bg=RED,
            fg=WHITE,
            font=("Arial", 16, "bold")
        ).pack(pady=18)

        self.content = tk.Frame(self.root, bg=BG)
        self.content.pack(fill="both", expand=True, padx=20, pady=20)

    # CLEAR PAGE
    def clear_page(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    # PAGE TITLE
    def page_title(self, title):
        tk.Label(
            self.content,
            text=title,
            bg=BG,
            fg=DARK,
            font=("Arial", 20, "bold")
        ).pack(anchor="w", pady=15)

    # DATABASE FETCH
    def fetch_donors(self, query="SELECT * FROM donors", values=()):
        conn = connect_db()
        cur = conn.cursor()
        cur.execute(query, values)
        data = cur.fetchall()
        conn.close()
        return data

    # TREEVIEW
    def create_table_view(self, parent):
        columns = (
            "ID", "Name", "Age", "Gender",
            "Blood Group", "Phone", "City",
            "Last Donation", "Availability"
        )

        tree = ttk.Treeview(
            parent,
            columns=columns,
            show="headings",
            height=15
        )

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=105, anchor="center")

        tree.pack(fill="both", expand=True, pady=10)
        return tree

    def fill_table(self, tree, data):
        for item in tree.get_children():
            tree.delete(item)

        for row in data:
            tree.insert("", "end", values=row)

    # DASHBOARD
    def dashboard_page(self):
        self.clear_page()
        self.page_title("Dashboard")

        data = self.fetch_donors()

        total = len(data)
        available = sum(1 for row in data if row[8] == "Available")
        unavailable = sum(1 for row in data if row[8] == "Unavailable")
        groups = len(set(row[4] for row in data))

        cards = tk.Frame(self.content, bg=BG)
        cards.pack(fill="x", pady=30)

        details = [
            ("Total Donors", total),
            ("Available Donors", available),
            ("Unavailable Donors", unavailable),
            ("Blood Groups", groups)
        ]

        for title, value in details:
            card = tk.Frame(cards, bg=WHITE, padx=20, pady=25)
            card.pack(side="left", fill="both", expand=True, padx=8)

            tk.Label(
                card, text=title, bg=WHITE,
                fg=DARK, font=("Arial", 12, "bold")
            ).pack()

            tk.Label(
                card, text=str(value), bg=WHITE,
                fg=RED, font=("Arial", 25, "bold")
            ).pack(pady=10)

        tk.Label(
            self.content,
            text="Welcome to Donor Care - Blood Donor Management System",
            bg=BG,
            fg=DARK,
            font=("Arial", 15)
        ).pack(pady=30)

    # ADD DONOR
    def add_page(self):
        self.clear_page()
        self.page_title("Add New Donor")
        self.form_page("add")

    # FORM
    def form_page(self, mode, row=None):
        frame = tk.Frame(self.content, bg=WHITE, padx=25, pady=20)
        frame.pack(anchor="nw", pady=10)

        labels = [
            "Donor Name", "Age", "Gender", "Blood Group",
            "Phone Number", "City", "Last Donation Date",
            "Availability"
        ]

        self.entries = {}

        for i, label in enumerate(labels):
            tk.Label(
                frame, text=label,
                bg=WHITE, fg=DARK,
                font=("Arial", 11, "bold")
            ).grid(row=i, column=0, sticky="w", pady=8, padx=10)

            if label == "Gender":
                widget = ttk.Combobox(
                    frame,
                    values=["Male", "Female", "Other"],
                    state="readonly",
                    width=28
                )

            elif label == "Blood Group":
                widget = ttk.Combobox(
                    frame,
                    values=[
                        "A+", "A-", "B+", "B-",
                        "O+", "O-", "AB+", "AB-"
                    ],
                    state="readonly",
                    width=28
                )

            elif label == "Availability":
                widget = ttk.Combobox(
                    frame,
                    values=["Available", "Unavailable"],
                    state="readonly",
                    width=28
                )

            else:
                widget = tk.Entry(
                    frame,
                    width=31,
                    font=("Arial", 11)
                )

            widget.grid(row=i, column=1, pady=8, padx=10)
            self.entries[label] = widget

        # Fill existing details during update.
        if row is not None:
            values = row[1:]

            for label, value in zip(labels, values):
                widget = self.entries[label]

                if isinstance(widget, ttk.Combobox):
                    widget.set(value)
                else:
                    widget.delete(0, tk.END)
                    widget.insert(0, value)

        button_text = "Update Donor" if mode == "update" else "Save Donor"

        tk.Button(
            frame,
            text=button_text,
            bg=RED,
            fg=WHITE,
            font=("Arial", 11, "bold"),
            width=20,
            command=lambda: self.save_donor(mode)
        ).grid(row=8, column=1, pady=20)

        tk.Button(
            frame,
            text="Clear Form",
            bg=DARK,
            fg=WHITE,
            width=20,
            command=self.clear_form
        ).grid(row=8, column=0, pady=20)

    def clear_form(self):
        for widget in self.entries.values():
            widget.delete(0, tk.END)

    # VALIDATION
    def get_form_values(self):
        labels = [
            "Donor Name", "Age", "Gender", "Blood Group",
            "Phone Number", "City", "Last Donation Date",
            "Availability"
        ]

        values = [
            self.entries[label].get().strip()
            for label in labels
        ]

        if any(value == "" for value in values):
            messagebox.showerror("Error", "Please fill all fields.")
            return None

        name, age, gender, group, phone, city, date, availability = values

        if not age.isdigit() or not 18 <= int(age) <= 65:
            messagebox.showerror(
                "Error",
                "Age must be between 18 and 65."
            )
            return None

        if not phone.isdigit() or len(phone) != 10:
            messagebox.showerror(
                "Error",
                "Enter a valid 10-digit phone number."
            )
            return None

        try:
            donation_date = datetime.strptime(
                date, "%Y-%m-%d"
            ).date()

            if donation_date > datetime.today().date():
                messagebox.showerror(
                    "Error",
                    "Donation date cannot be in future."
                )
                return None

        except ValueError:
            messagebox.showerror(
                "Error",
                "Date format must be YYYY-MM-DD."
            )
            return None

        return (
            name, int(age), gender, group, phone,
            city, date, availability
        )

    # SAVE / UPDATE
    def save_donor(self, mode):
        values = self.get_form_values()

        if values is None:
            return

        conn = connect_db()
        cur = conn.cursor()

        try:
            if mode == "add":
                cur.execute("""
                    INSERT INTO donors
                    (name, age, gender, blood_group, phone,
                     city, last_donation, availability)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, values)

                message = "Donor added successfully!"

            else:
                if self.selected_id is None:
                    messagebox.showerror(
                        "Error",
                        "Please select a donor to update."
                    )
                    return

                cur.execute("""
                    UPDATE donors SET
                    name=?, age=?, gender=?, blood_group=?,
                    phone=?, city=?, last_donation=?, availability=?
                    WHERE donor_id=?
                """, values + (self.selected_id,))

                message = "Donor updated successfully!"

            conn.commit()

        except sqlite3.Error as error:
            messagebox.showerror("Database Error", str(error))
            return

        finally:
            conn.close()

        self.selected_id = None
        messagebox.showinfo("Success", message)
        self.dashboard_page()

    # VIEW ALL
    def view_page(self):
        self.clear_page()
        self.page_title("View All Donors")

        tree = self.create_table_view(self.content)
        self.fill_table(tree, self.fetch_donors())

    # SEARCH BY NAME / BLOOD GROUP
    def search_page(self):
        self.clear_page()
        self.page_title("Search Donor")

        search_frame = tk.Frame(
            self.content,
            bg=WHITE,
            padx=15,
            pady=15
        )
        search_frame.pack(fill="x")

        tk.Label(
            search_frame,
            text="Search by Name:",
            bg=WHITE,
            font=("Arial", 11, "bold")
        ).pack(side="left", padx=5)

        name_entry = tk.Entry(search_frame, width=22)
        name_entry.pack(side="left", padx=5)

        tk.Label(
            search_frame,
            text="Blood Group:",
            bg=WHITE,
            font=("Arial", 11, "bold")
        ).pack(side="left", padx=5)

        group_box = ttk.Combobox(
            search_frame,
            values=[
                "All", "A+", "A-", "B+", "B-",
                "O+", "O-", "AB+", "AB-"
            ],
            state="readonly",
            width=10
        )

        group_box.set("All")
        group_box.pack(side="left", padx=5)

        tree = self.create_table_view(self.content)

        def search():
            name = name_entry.get().strip()
            group = group_box.get()

            query = "SELECT * FROM donors WHERE name LIKE ?"
            values = ["%" + name + "%"]

            if group != "All":
                query += " AND blood_group=?"
                values.append(group)

            self.fill_table(
                tree,
                self.fetch_donors(query, tuple(values))
            )

        tk.Button(
            search_frame,
            text="Search",
            bg=RED,
            fg=WHITE,
            command=search
        ).pack(side="left", padx=10)

    # UPDATE DONOR
    def update_page(self):
        self.clear_page()
        self.page_title("Update Donor")

        tk.Label(
            self.content,
            text="Select a donor from the list and click Update Selected.",
            bg=BG,
            fg=DARK
        ).pack(anchor="w")

        tree = self.create_table_view(self.content)
        self.fill_table(tree, self.fetch_donors())

        def load_selected():
            selected = tree.selection()

            if not selected:
                messagebox.showwarning(
                    "Warning",
                    "Please select a donor."
                )
                return

            row = tree.item(selected[0])["values"]
            self.selected_id = row[0]

            self.clear_page()
            self.page_title("Edit Donor Details")
            self.form_page("update", row)

        tk.Button(
            self.content,
            text="Update Selected Donor",
            bg=RED,
            fg=WHITE,
            font=("Arial", 11, "bold"),
            command=load_selected
        ).pack(pady=10)

    # DELETE DONOR
    def delete_page(self):
        self.clear_page()
        self.page_title("Delete Donor")

        tree = self.create_table_view(self.content)
        self.fill_table(tree, self.fetch_donors())

        def delete_selected():
            selected = tree.selection()

            if not selected:
                messagebox.showwarning(
                    "Warning",
                    "Please select a donor."
                )
                return

            row = tree.item(selected[0])["values"]

            confirm = messagebox.askyesno(
                "Confirm Delete",
                "Are you sure you want to delete " + str(row[1]) + "?"
            )

            if confirm:
                conn = connect_db()
                cur = conn.cursor()

                try:
                    cur.execute(
                        "DELETE FROM donors WHERE donor_id=?",
                        (row[0],)
                    )
                    conn.commit()

                except sqlite3.Error as error:
                    messagebox.showerror("Database Error", str(error))
                    return

                finally:
                    conn.close()

                messagebox.showinfo(
                    "Success",
                    "Donor deleted successfully!"
                )

                self.fill_table(tree, self.fetch_donors())

        tk.Button(
            self.content,
            text="Delete Selected Donor",
            bg=RED,
            fg=WHITE,
            font=("Arial", 11, "bold"),
            command=delete_selected
        ).pack(pady=10)

    # AVAILABLE DONORS
    def available_page(self):
        self.clear_page()
        self.page_title("Available Donors")

        tree = self.create_table_view(self.content)

        data = self.fetch_donors(
            "SELECT * FROM donors WHERE availability=?",
            ("Available",)
        )

        self.fill_table(tree, data)

    # UNAVAILABLE DONORS
    def unavailable_page(self):
        self.clear_page()
        self.page_title("Unavailable Donors")

        tree = self.create_table_view(self.content)

        data = self.fetch_donors(
            "SELECT * FROM donors WHERE availability=?",
            ("Unavailable",)
        )

        self.fill_table(tree, data)

    # BLOOD GROUP STATISTICS
    def statistics_page(self):
        self.clear_page()
        self.page_title("Blood Group Statistics")

        data = self.fetch_donors("""
            SELECT blood_group, COUNT(*)
            FROM donors
            GROUP BY blood_group
            ORDER BY blood_group
        """)

        frame = tk.Frame(
            self.content,
            bg=WHITE,
            padx=30,
            pady=20
        )
        frame.pack(anchor="nw", pady=15)

        tk.Label(
            frame,
            text="Blood Group",
            bg=WHITE,
            font=("Arial", 12, "bold")
        ).grid(row=0, column=0, padx=25, pady=10)

        tk.Label(
            frame,
            text="Total Donors",
            bg=WHITE,
            font=("Arial", 12, "bold")
        ).grid(row=0, column=1, padx=25, pady=10)

        if not data:
            tk.Label(
                frame,
                text="No donor records available.",
                bg=WHITE,
                fg=DARK
            ).grid(row=1, column=0, columnspan=2, pady=10)

        for i, row in enumerate(data, start=1):
            tk.Label(
                frame,
                text=row[0],
                bg=WHITE
            ).grid(row=i, column=0, padx=25, pady=8)

            tk.Label(
                frame,
                text=row[1],
                bg=WHITE
            ).grid(row=i, column=1, padx=25, pady=8)


# RUN APPLICATION
if __name__ == "__main__":
    create_table()

    root = tk.Tk()
    app = BloodDonorSystem(root)
    root.mainloop()