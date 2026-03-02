# app.py
from flask import Flask, jsonify, request, render_template, send_from_directory
import sqlite3
import os

# --- Basic Flask App Setup ---
app = Flask(__name__, static_folder='static', template_folder='templates')

# --- Database Setup ---
DB_NAME = 'hospital.db'

def get_db_connection():
    """Creates a connection to the SQLite database."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initializes the database and creates tables if they don't exist."""
    if os.path.exists(DB_NAME):
        return # Database already exists

    conn = get_db_connection()
    cursor = conn.cursor()

    # --- Create Patients Table ---
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            gender TEXT NOT NULL,
            contact TEXT NOT NULL,
            address TEXT
        )
    ''')

    # --- Create Doctors Table ---
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS doctors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            specialty TEXT NOT NULL,
            contact TEXT NOT NULL
        )
    ''')

    # --- Create Appointments Table ---
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER,
            doctor_id INTEGER,
            appointment_date TEXT NOT NULL,
            reason TEXT,
            FOREIGN KEY (patient_id) REFERENCES patients (id),
            FOREIGN KEY (doctor_id) REFERENCES doctors (id)
        )
    ''')
    conn.commit()
    conn.close()
    print("Database initialized.")


# --- API Endpoints ---

# --- Patient Management ---
@app.route('/api/patients', methods=['GET'])
def get_patients():
    conn = get_db_connection()
    patients = conn.execute('SELECT * FROM patients').fetchall()
    conn.close()
    return jsonify([dict(row) for row in patients])

@app.route('/api/patients', methods=['POST'])
def add_patient():
    new_patient = request.json
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('INSERT INTO patients (name, age, gender, contact, address) VALUES (?, ?, ?, ?, ?)',
                   (new_patient['name'], new_patient['age'], new_patient['gender'], new_patient['contact'], new_patient.get('address')))
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return jsonify({'id': new_id, **new_patient}), 201

@app.route('/api/patients/<int:patient_id>', methods=['PUT'])
def update_patient(patient_id):
    patient_data = request.json
    conn = get_db_connection()
    conn.execute('UPDATE patients SET name = ?, age = ?, gender = ?, contact = ?, address = ? WHERE id = ?',
                 (patient_data['name'], patient_data['age'], patient_data['gender'], patient_data['contact'], patient_data.get('address'), patient_id))
    conn.commit()
    conn.close()
    return jsonify({'message': 'Patient updated successfully'})

@app.route('/api/patients/<int:patient_id>', methods=['DELETE'])
def delete_patient(patient_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM patients WHERE id = ?', (patient_id,))
    conn.commit()
    conn.close()
    return jsonify({'message': 'Patient deleted successfully'})


# --- Doctor Management ---
@app.route('/api/doctors', methods=['GET'])
def get_doctors():
    conn = get_db_connection()
    doctors = conn.execute('SELECT * FROM doctors').fetchall()
    conn.close()
    return jsonify([dict(row) for row in doctors])

@app.route('/api/doctors', methods=['POST'])
def add_doctor():
    new_doctor = request.json
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('INSERT INTO doctors (name, specialty, contact) VALUES (?, ?, ?)',
                   (new_doctor['name'], new_doctor['specialty'], new_doctor['contact']))
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return jsonify({'id': new_id, **new_doctor}), 201

@app.route('/api/doctors/<int:doctor_id>', methods=['PUT'])
def update_doctor(doctor_id):
    doctor_data = request.json
    conn = get_db_connection()
    conn.execute('UPDATE doctors SET name = ?, specialty = ?, contact = ? WHERE id = ?',
                 (doctor_data['name'], doctor_data['specialty'], doctor_data['contact'], doctor_id))
    conn.commit()
    conn.close()
    return jsonify({'message': 'Doctor updated successfully'})

@app.route('/api/doctors/<int:doctor_id>', methods=['DELETE'])
def delete_doctor(doctor_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM doctors WHERE id = ?', (doctor_id,))
    conn.commit()
    conn.close()
    return jsonify({'message': 'Doctor deleted successfully'})


# --- Appointment Management ---
@app.route('/api/appointments', methods=['GET'])
def get_appointments():
    conn = get_db_connection()
    query = """
        SELECT
            a.id, a.appointment_date, a.reason,
            p.name as patient_name,
            d.name as doctor_name
        FROM appointments a
        JOIN patients p ON a.patient_id = p.id
        JOIN doctors d ON a.doctor_id = d.id
    """
    appointments = conn.execute(query).fetchall()
    conn.close()
    return jsonify([dict(row) for row in appointments])

@app.route('/api/appointments', methods=['POST'])
def add_appointment():
    new_appointment = request.json
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('INSERT INTO appointments (patient_id, doctor_id, appointment_date, reason) VALUES (?, ?, ?, ?)',
                   (new_appointment['patient_id'], new_appointment['doctor_id'], new_appointment['appointment_date'], new_appointment.get('reason')))
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return jsonify({'id': new_id, **new_appointment}), 201

@app.route('/api/appointments/<int:appointment_id>', methods=['PUT'])
def update_appointment(appointment_id):
    appointment_data = request.json
    conn = get_db_connection()
    conn.execute('UPDATE appointments SET patient_id = ?, doctor_id = ?, appointment_date = ?, reason = ? WHERE id = ?',
                 (appointment_data['patient_id'], appointment_data['doctor_id'], appointment_data['appointment_date'], appointment_data.get('reason'), appointment_id))
    conn.commit()
    conn.close()
    return jsonify({'message': 'Appointment updated successfully'})

@app.route('/api/appointments/<int:appointment_id>', methods=['DELETE'])
def delete_appointment(appointment_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM appointments WHERE id = ?', (appointment_id,))
    conn.commit()
    conn.close()
    return jsonify({'message': 'Appointment deleted successfully'})


# --- Frontend Routes ---
@app.route('/')
def index():
    """Serves the main HTML page."""
    return render_template('index.html')

# --- Main Execution ---
if __name__ == '__main__':
    with app.app_context():
        init_db()
    app.run(debug=True)
