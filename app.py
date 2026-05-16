from flask import Flask, render_template, request, redirect, flash
import pyodbc

app = Flask(__name__)
app.secret_key = "my_secret_key_123"

# SQL Server Connection String
CONN_STRING = (
    "Driver={ODBC Driver 17 for SQL Server};"
    "Server=localhost;"  
    "Database=StudentAdmissionDB;"
    "Trusted_Connection=yes;"
)

def get_db_connection():
    return pyodbc.connect(CONN_STRING)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/apply', methods=['POST'])
def apply():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        cnic = request.form['cnic']
        gender = request.form['gender']
        dob = request.form['dob']
        program = request.form['program']
        matric = request.form['matric']
        inter = request.form['inter']
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        try:
            # 1. Insert into Students Table
            student_query = """
                INSERT INTO Students (FullName, Email, Phone, CNIC, Gender, DOB) 
                OUTPUT INSERTED.StudentID
                VALUES (?, ?, ?, ?, ?, ?)
            """
            cursor.execute(student_query, (name, email, phone, cnic, gender, dob))
            student_id = cursor.fetchone()[0]
            
            # 2. Insert into Admissions Table
            admission_query = """
                INSERT INTO Admissions (StudentID, ProgramName, MatricMarks, InterMarks) 
                VALUES (?, ?, ?, ?)
            """
            cursor.execute(admission_query, (student_id, program, matric, inter))
            
            conn.commit()
            flash("Application Submitted Successfully to SQL Server!", "success")
        except Exception as e:
            conn.rollback()
            flash(f"Database Error: {str(e)}", "danger")
        finally:
            cursor.close()
            conn.close()
            
        return redirect('/')

@app.route('/admin')
def admin_panel():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = """
        SELECT a.AdmissionID, s.FullName, s.Email, a.ProgramName, a.InterMarks, a.AdmissionStatus 
        FROM Admissions a 
        JOIN Students s ON a.StudentID = s.StudentID
    """
    cursor.execute(query)
    rows = cursor.fetchall()
    
    applications = []
    for row in rows:
        applications.append({
            'admission_id': row[0],
            'full_name': row[1],
            'email': row[2],
            'program_name': row[3],
            'inter_marks': row[4],
            'status': row[5]
        })
        
    cursor.close()
    conn.close()
    return render_template('admin.html', applications=applications)

if __name__ == '__main__':
    app.run(debug=True)