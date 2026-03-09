from flask import Flask,render_template,request,redirect,session,send_file
import sqlite3
from database import create_tables
from camera import capture_face, gen_frames
from time_check import is_class_time
from fpdf import FPDF
import csv
from flask import Response





app = Flask(__name__)
app.secret_key="secret"

create_tables()

def db():
    return sqlite3.connect("database.db")

@app.route("/",methods=["GET","POST"])
def admin_login():
    if request.method=="POST":
        u=request.form["username"]
        p=request.form["password"]

        cur=db().cursor()
        cur.execute("SELECT * FROM admin WHERE username=? AND password=?",(u,p))
        if cur.fetchone():
            session["admin"]=True
            return redirect("/admin")

    return render_template("admin_login.html")

@app.route("/student",methods=["GET","POST"])
def student_login():
    if request.method=="POST":
        name=request.form["name"]
        reg=request.form["regno"]

        cur=db().cursor()
        cur.execute("SELECT * FROM students WHERE name=? AND regno=?",(name,reg))
        if cur.fetchone():
            session["student"]=reg
            return redirect("/student_dashboard")

    return render_template("student_login.html")

@app.route("/admin")
def admin_dashboard():
    return render_template("admin_dashboard.html")

@app.route("/register",methods=["GET","POST"])
def register():
    if request.method=="POST":
        reg=request.form["regno"]
        name=request.form["name"]

        con=db()
        cur=con.cursor()
        cur.execute("INSERT OR REPLACE INTO students VALUES(?,?)",(reg,name))
        con.commit()

        capture_face(reg)

    return render_template("register_face.html")

# @app.route("/attendance")
# def attendance():
#     if is_class_time():
#         recognize_faces()
#     else:
#         return "<h2>Attendance allowed only during class hours!</h2>"

#     return render_template("live_attendance.html")

@app.route("/attendance")
def attendance():
    return render_template("live_attendance.html")



@app.route("/today")
def today():
    cur=db().cursor()
    cur.execute("SELECT * FROM attendance ORDER BY regno ASC")
    data=cur.fetchall()
    return render_template("today_attendance.html",data=data)

@app.route("/logs")
def logs():
    cur=db().cursor()
    cur.execute("SELECT * FROM attendance ORDER BY regno ASC")
    data=cur.fetchall()
    return render_template("logs.html",data=data)

@app.route("/student_dashboard")
def student_dashboard():
    reg=session["student"]
    cur=db().cursor()
    cur.execute("SELECT * FROM attendance WHERE regno=?",(reg,))
    data=cur.fetchall()
    return render_template("student_dashboard.html",data=data)

@app.route("/download_pdf")
def download_pdf():

    cur = db().cursor()
    cur.execute("SELECT regno,name,hour,datetime,status FROM attendance")
    rows = cur.fetchall()

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=10)

    for r in rows:
        line = " | ".join(map(str,r))
        pdf.cell(0,8,line,ln=True)

    pdf.output("attendance.pdf")

    return send_file("attendance.pdf", as_attachment=True)

@app.route("/download_csv")
def download_csv():

    cur = db().cursor()
    cur.execute("SELECT regno,name,hour,datetime,confidence,status FROM attendance")
    rows = cur.fetchall()

    def generate():
        yield "RegNo,Name,Hour,DateTime,Confidence,Status\n"
        for r in rows:
            yield ",".join(map(str,r)) + "\n"

    return Response(generate(),
        mimetype="text/csv",
        headers={"Content-Disposition":"attachment;filename=attendance.csv"})



@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

@app.route('/video_feed')
def video_feed():
    return Response(gen_frames(),
        mimetype='multipart/x-mixed-replace; boundary=frame')













def connect():
    return sqlite3.connect("database.db")

@app.route("/database")
def show_database():
    db = connect()
    cur = db.cursor()

    cur.execute("SELECT * FROM students")
    students = cur.fetchall()

    cur.execute("SELECT * FROM attendance")
    attendance = cur.fetchall()

    cur.execute("SELECT * FROM admin")
    admin = cur.fetchall()

    db.close()

    return render_template("database.html",
                           students=students,
                           attendance=attendance,
                           admin=admin)

if __name__ == "__main__":
    app.run(debug=True)



