import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector
from mysql.connector import Error
from datetime import datetime

# ===================== MYSQL CONFIGURATION =====================
DB_CONFIG = {
    "host": "localhost",      # Change if using a remote server
    "user": "root",           # Your MySQL username
    "password": "SHARIQ050874650",           # Your MySQL password
    "database": "hospital_db" # The database name you created
}

# ===================== DATABASE SETUP =====================
def init_db():
    """Create the patients table if it doesn't exist."""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cur = conn.cursor()
        cur.execute('''
            CREATE TABLE IF NOT EXISTS patients (
                id INT AUTO_INCREMENT PRIMARY KEY,
                register_number VARCHAR(50) UNIQUE NOT NULL,
                name VARCHAR(100) NOT NULL,
                place VARCHAR(100),
                doctor VARCHAR(100),
                age INT,
                gender VARCHAR(10),
                contact VARCHAR(20),
                admission_date DATE,
                diagnosis TEXT
            )
        ''')
        conn.commit()
    except Error as e:
        messagebox.showerror("Database Error", f"Could not initialise database:\n{e}")
    finally:
        if conn.is_connected():
            cur.close()
            conn.close()

# ===================== DATABASE OPERATIONS =====================
def get_connection():
    """Return a new MySQL connection."""
    return mysql.connector.connect(**DB_CONFIG)

def add_patient(reg_no, name, place, doctor, age, gender, contact, admission, diagnosis):
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute('''
            INSERT INTO patients (register_number, name, place, doctor, age, gender, contact, admission_date, diagnosis)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        ''', (reg_no, name, place, doctor, age, gender, contact, admission, diagnosis))
        conn.commit()
        return True
    except mysql.connector.IntegrityError:
        return False   # duplicate register number
    except Error as e:
        messagebox.showerror("Error", f"Database error: {e}")
        return False
    finally:
        cur.close()
        conn.close()

def update_patient(patient_id, reg_no, name, place, doctor, age, gender, contact, admission, diagnosis):
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute('''
            UPDATE patients
            SET register_number=%s, name=%s, place=%s, doctor=%s, age=%s, gender=%s, contact=%s, admission_date=%s, diagnosis=%s
            WHERE id=%s
        ''', (reg_no, name, place, doctor, age, gender, contact, admission, diagnosis, patient_id))
        conn.commit()
    except Error as e:
        messagebox.showerror("Error", f"Update failed: {e}")
    finally:
        cur.close()
        conn.close()

def delete_patient(patient_id):
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("DELETE FROM patients WHERE id=%s", (patient_id,))
        conn.commit()
    except Error as e:
        messagebox.showerror("Error", f"Deletion failed: {e}")
    finally:
        cur.close()
        conn.close()

def search_patients(keyword):
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute('''
            SELECT * FROM patients
            WHERE register_number LIKE %s OR name LIKE %s
        ''', (f'%{keyword}%', f'%{keyword}%'))
        rows = cur.fetchall()
        return rows
    except Error as e:
        messagebox.showerror("Error", f"Search failed: {e}")
        return []
    finally:
        cur.close()
        conn.close()

def fetch_all_patients():
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("SELECT * FROM patients ORDER BY id DESC")
        rows = cur.fetchall()
        return rows
    except Error as e:
        messagebox.showerror("Error", f"Could not fetch records: {e}")
        return []
    finally:
        cur.close()
        conn.close()

# ===================== GUI APPLICATION =====================
class HospitalApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Hospital Patient Management System (MySQL)")
        self.root.geometry("1100x600")
        self.root.resizable(True, True)

        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Treeview.Heading", font=('Segoe UI', 9, 'bold'))

        # Variables
        self.var_id = tk.StringVar()
        self.var_reg = tk.StringVar()
        self.var_name = tk.StringVar()
        self.var_place = tk.StringVar()
        self.var_doctor = tk.StringVar()
        self.var_age = tk.StringVar()
        self.var_gender = tk.StringVar()
        self.var_contact = tk.StringVar()
        self.var_admission = tk.StringVar()
        self.var_diagnosis = tk.StringVar()
        self.var_search = tk.StringVar()

        self.create_widgets()
        self.refresh_table()

    def create_widgets(self):
        # --- Input Frame ---
        input_frame = ttk.LabelFrame(self.root, text="Patient Information", padding=10)
        input_frame.pack(fill=tk.X, padx=10, pady=5)

        # Row 0
        ttk.Label(input_frame, text="Register No.*").grid(row=0, column=0, sticky=tk.W, padx=5, pady=2)
        ttk.Entry(input_frame, textvariable=self.var_reg, width=18).grid(row=0, column=1, padx=5, pady=2)

        ttk.Label(input_frame, text="Name*").grid(row=0, column=2, sticky=tk.W, padx=5, pady=2)
        ttk.Entry(input_frame, textvariable=self.var_name, width=22).grid(row=0, column=3, padx=5, pady=2)

        ttk.Label(input_frame, text="Place").grid(row=0, column=4, sticky=tk.W, padx=5, pady=2)
        ttk.Entry(input_frame, textvariable=self.var_place, width=22).grid(row=0, column=5, padx=5, pady=2)

        # Row 1
        ttk.Label(input_frame, text="Prescribed Doctor").grid(row=1, column=0, sticky=tk.W, padx=5, pady=2)
        ttk.Entry(input_frame, textvariable=self.var_doctor, width=18).grid(row=1, column=1, padx=5, pady=2)

        ttk.Label(input_frame, text="Age").grid(row=1, column=2, sticky=tk.W, padx=5, pady=2)
        ttk.Entry(input_frame, textvariable=self.var_age, width=22).grid(row=1, column=3, padx=5, pady=2)

        ttk.Label(input_frame, text="Gender").grid(row=1, column=4, sticky=tk.W, padx=5, pady=2)
        gender_combo = ttk.Combobox(input_frame, textvariable=self.var_gender, values=["Male", "Female", "Other"], width=20, state="readonly")
        gender_combo.grid(row=1, column=5, padx=5, pady=2)
        gender_combo.set("")

        # Row 2
        ttk.Label(input_frame, text="Contact").grid(row=2, column=0, sticky=tk.W, padx=5, pady=2)
        ttk.Entry(input_frame, textvariable=self.var_contact, width=18).grid(row=2, column=1, padx=5, pady=2)

        ttk.Label(input_frame, text="Admission Date").grid(row=2, column=2, sticky=tk.W, padx=5, pady=2)
        ttk.Entry(input_frame, textvariable=self.var_admission, width=22).grid(row=2, column=3, padx=5, pady=2)
        ttk.Label(input_frame, text="(YYYY-MM-DD)").grid(row=2, column=4, sticky=tk.W)

        ttk.Label(input_frame, text="Diagnosis").grid(row=2, column=4, sticky=tk.W, padx=(0,5))
        ttk.Entry(input_frame, textvariable=self.var_diagnosis, width=22).grid(row=2, column=5, padx=5, pady=2)

        # Buttons
        btn_frame = ttk.Frame(input_frame)
        btn_frame.grid(row=3, column=0, columnspan=6, pady=10)
        ttk.Button(btn_frame, text="Add Patient", command=self.add_patient).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Update", command=self.update_patient).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Delete", command=self.delete_patient).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Clear", command=self.clear_fields).pack(side=tk.LEFT, padx=5)

        # --- Search Bar ---
        search_frame = ttk.Frame(self.root)
        search_frame.pack(fill=tk.X, padx=10, pady=5)
        ttk.Label(search_frame, text="Search (Reg No. / Name):").pack(side=tk.LEFT, padx=5)
        ttk.Entry(search_frame, textvariable=self.var_search, width=30).pack(side=tk.LEFT, padx=5)
        ttk.Button(search_frame, text="Search", command=self.search_patient).pack(side=tk.LEFT, padx=5)
        ttk.Button(search_frame, text="Show All", command=self.refresh_table).pack(side=tk.LEFT, padx=5)

        # --- Table ---
        table_frame = ttk.Frame(self.root)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        columns = ("ID", "Reg No.", "Name", "Place", "Doctor", "Age", "Gender", "Contact", "Admission", "Diagnosis")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="browse")

        col_widths = [30, 80, 120, 100, 120, 50, 70, 100, 100, 120]
        for col, width in zip(columns, col_widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width, anchor=tk.CENTER)

        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.pack(fill=tk.BOTH, expand=True)

        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

    # ---------- CRUD Handlers ----------
    def clear_fields(self):
        for var in [self.var_id, self.var_reg, self.var_name, self.var_place, self.var_doctor,
                    self.var_age, self.var_gender, self.var_contact, self.var_admission, self.var_diagnosis]:
            var.set("")

    def add_patient(self):
        reg = self.var_reg.get().strip()
        name = self.var_name.get().strip()
        if not reg or not name:
            messagebox.showerror("Error", "Register number and name are required.")
            return

        age = self.var_age.get().strip()
        if age and not age.isdigit():
            messagebox.showerror("Error", "Age must be a number.")
            return

        success = add_patient(
            reg, name,
            self.var_place.get().strip(),
            self.var_doctor.get().strip(),
            age,
            self.var_gender.get().strip(),
            self.var_contact.get().strip(),
            self.var_admission.get().strip() or None,
            self.var_diagnosis.get().strip()
        )
        if success:
            messagebox.showinfo("Success", "Patient added successfully.")
            self.refresh_table()
            self.clear_fields()
        else:
            messagebox.showerror("Error", "Register number already exists.")

    def update_patient(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No selection", "Please select a patient to update.")
            return

        reg = self.var_reg.get().strip()
        name = self.var_name.get().strip()
        if not reg or not name:
            messagebox.showerror("Error", "Register number and name are required.")
            return

        patient_id = self.var_id.get()
        age = self.var_age.get().strip()
        if age and not age.isdigit():
            messagebox.showerror("Error", "Age must be a number.")
            return

        update_patient(
            patient_id, reg, name,
            self.var_place.get().strip(),
            self.var_doctor.get().strip(),
            age,
            self.var_gender.get().strip(),
            self.var_contact.get().strip(),
            self.var_admission.get().strip() or None,
            self.var_diagnosis.get().strip()
        )
        messagebox.showinfo("Success", "Patient record updated.")
        self.refresh_table()
        self.clear_fields()

    def delete_patient(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No selection", "Please select a patient to delete.")
            return

        patient_id = self.var_id.get()
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this patient?"):
            delete_patient(patient_id)
            messagebox.showinfo("Deleted", "Patient record deleted.")
            self.refresh_table()
            self.clear_fields()

    def search_patient(self):
        keyword = self.var_search.get().strip()
        if not keyword:
            self.refresh_table()
            return
        rows = search_patients(keyword)
        self.populate_table(rows)

    def refresh_table(self):
        rows = fetch_all_patients()
        self.populate_table(rows)

    def populate_table(self, rows):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for row in rows:
            self.tree.insert("", tk.END, values=row)

    def on_tree_select(self, event):
        selected = self.tree.selection()
        if selected:
            item = self.tree.item(selected[0])
            values = item["values"]
            if values:
                self.var_id.set(values[0])
                self.var_reg.set(values[1])
                self.var_name.set(values[2])
                self.var_place.set(values[3] if values[3] else "")
                self.var_doctor.set(values[4] if values[4] else "")
                self.var_age.set(values[5] if values[5] else "")
                self.var_gender.set(values[6] if values[6] else "")
                self.var_contact.set(values[7] if values[7] else "")
                # admission_date is a date object, convert to string
                adm = values[8]
                if isinstance(adm, datetime):
                    adm = adm.strftime("%Y-%m-%d")
                self.var_admission.set(adm if adm else "")
                self.var_diagnosis.set(values[9] if values[9] else "")
        else:
            self.clear_fields()

# ===================== MAIN =====================
if __name__ == "__main__":
    init_db()
    root = tk.Tk()
    app = HospitalApp(root)
    root.mainloop()