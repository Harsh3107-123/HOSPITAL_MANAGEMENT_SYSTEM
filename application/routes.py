from flask import current_app as app, jsonify, request, render_template, Response
import csv
from io import StringIO
from sqlalchemy.exc import IntegrityError
from application.database import db
from flask_security import hash_password,auth_required,roles_required,current_user,verify_password,login_user
from application.models import *
from .utils import appointment,roles
from datetime import datetime,timedelta
# from werkzeug.security import generate_password_hash,check_password_hash

@app.route("/",methods=["GET"])
def home():
    return render_template("index.html")

#the thing here is that we need to only post as the get request will be handled by VUE
@app.post("/api/register_patient")
def create_user():
    data = request.get_json(silent=True) or {}
    if not isinstance(data, dict):
        return jsonify(message="Invalid registration details."), 400
    email = str(data.get("email", "")).strip().lower()
    username = str(data.get("username", "")).strip()
    password = data.get("password", "")
    mobile = str(data.get("mobile_no", "")).strip() or None
    if not email or "@" not in email or not username or not isinstance(password, str):
        return jsonify(message="Email, username, and password are required."), 400
    if app.config.get("PORTFOLIO_INTERACTIVE"):
        if not email.endswith(("@example.com", "@example.org", "@example.net")):
            return jsonify(message="Use a fictional email address ending in @example.com."), 400
        mobile = None
    if not 8 <= len(password) <= 128 or len(email) > 254 or len(username) > 80:
        return jsonify(message="Use a password of 8 to 128 characters and a short username."), 400
    try:
        app.security.datastore.create_user(
            email=email, username=username, password=hash_password(password),
            mobile_no=mobile, roles=["patient"],
        )
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(message="That email, username, or phone number is already registered."), 409
    return jsonify(message="Registration successful. You can now log in."), 201


@app.route("/api/login",methods=["POST"])
def login_patient():
    data=request.get_json()
    user=app.security.datastore.find_user(email=data["email"])
    if user:
        if user.active:
            if verify_password(data["password"],user.password):
                login_user(user)
                return jsonify({
                    "id":user.id,
                    "username":user.username,
                    "auth-token":user.get_auth_token(),
                    "roles":roles(user.roles),
                    "message":"Login successfull"
                    # "roles":user.roles
                })
            else:
                return jsonify({
                    "message":"Invalid Password"
                }),401
        else:
            return jsonify({
                "message":"You are blacklisted by admin"
            })
    return jsonify({
        "message":"User not found , because of Invalid email"
    }),404
    
    

# patient routes
@app.route("/api/patient/dashboard")
@auth_required("token")
@roles_required("patient")
def patient_info():
    patient=current_user
    departments=[{"id":department.id,"name" : department.department_name}for department in Department.query.all()]
    upcoming_appointments=appointment(patient.id,"booked")

         
    return jsonify({
        "patient":patient.username,
        "departments":departments,
        "upcoming_appointments":upcoming_appointments
    
    })
    
@app.route("/api/appointment_cancel/<int:appoint_id>",methods=["PUT"])
@auth_required("token")
@roles_required("patient")
def cancel(appoint_id):
    appointment = Appointment.query.filter_by(
        id=appoint_id, patient_id=current_user.id, status="booked"
    ).with_for_update().first()
    if appointment is None:
        return jsonify(message="Appointment unavailable."), 404

    slot = Doctor_Availability.query.filter_by(
        doctor_id=appointment.doctor_id, date=appointment.date,
        starttime=appointment.start_time, endtime=appointment.end_time,
    ).with_for_update().first()
    if slot is not None:
        slot.is_booked = False
    appointment.status = "cancel"
    if appointment.treatment is not None:
        db.session.delete(appointment.treatment)
    db.session.commit()
    return jsonify(message="Appointment cancelled.")


@app.route("/api/patient/dashboard/history")
@auth_required("token")
@roles_required("patient")
def patient_history():
    patient=current_user
    history=[]
    for appointment in Appointment.query.filter_by(patient_id=patient.id,status="completed"):
        details={}
        details["id"]=appointment.id
        details["date"]=appointment.date
        details["doctor_name"]=(User.query.get(appointment.doctor_id)).username
        details["visit_type"]=appointment.visit_type
        treatment=appointment.treatment
        details["test_done"]=treatment.test_done
        details["diagnosis"]=treatment.diagnosis
        details["prescription"]=treatment.prescription
        details["medicine_and_doctor_notes"]=treatment.notes
        history.append(details)
    return jsonify({
        "patient":current_user.username,
        "history":history
    })


@app.route("/api/patient/department_details/<int:dept_id>")
@auth_required("token")
@roles_required("patient")
def department_details(dept_id):
    department=Department.query.get(dept_id)
    department_details={"name":department.department_name,"description":department.description,"doctors":[{"name":doctor.username,"id":doctor.id} for doctor in department.doctors]}
    return jsonify(department_details)

@app.route("/api/patient/department_details/doctor_details/<int:doct_id>")
@auth_required("token")
@roles_required("patient")
def doctor_details(doct_id):
    doctor=User.query.get(doct_id)
    return jsonify({

        "name":doctor.username,
        "Department/Specialization":(Department.query.get(doctor.department)).department_name,
        "description":doctor.description}
    )
    
@app.route("/api/patient/department_details/<int:doct_id>/doctor_availability", methods=["GET","POST"])
@auth_required("token")
@roles_required("patient")
def booking(doct_id):

    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        try:
            day = datetime.strptime(data["date"], "%Y-%m-%d").date()
            start = datetime.strptime(data["start_time"], "%H:%M").time()
        except (KeyError, TypeError, ValueError):
            return jsonify(message="Invalid appointment date or time."), 400

        slot = Doctor_Availability.query.filter_by(
            doctor_id=doct_id, date=day, starttime=start,
            is_available=True, is_booked=False,
        ).with_for_update().first()
        if slot is None or day < datetime.today().date():
            return jsonify(message="That appointment slot is unavailable."), 409

        slot.is_booked = True
        db.session.add(Appointment(
            patient_id=current_user.id, doctor_id=doct_id, date=day,
            start_time=slot.starttime, end_time=slot.endtime,
            status="booked", treatment=Treatment(),
        ))
        db.session.commit()
        return jsonify(message="Appointment booked successfully."), 200

    if request.method == "GET":

        today = datetime.today().date()   

        datetime_data = Doctor_Availability.query.filter_by(
            doctor_id=doct_id,
            is_available=True,
            is_booked=False
        ).all()

        all_time = []

        if len(datetime_data):

            for slot in datetime_data:

                if slot.date >= today:

                    date_time = {
                        "date": slot.date.strftime("%Y-%m-%d"),
                        "starttime": slot.starttime.strftime("%H:%M"),
                        "endtime": slot.endtime.strftime("%H:%M"),
                        "isbooked": str(slot.is_booked)
                    }

                    all_time.append(date_time)

        else:
            return jsonify({
                "message": "slots will be soon updated"
            })

        return jsonify(all_time)
    
@app.route("/api/patient/edit",methods=["GET","PUT"])
@auth_required("token")
@roles_required("patient")
def edit():
    if request.method=="GET":
        user=current_user
        user_details={
            "username":user.username,
            "description":user.description if user.description else "no description is currently present",
            "mobile_no":user.mobile_no,
            "email":user.email
        }
        return user_details
    
    
    if request.method=="PUT":
        user = current_user
        data = request.get_json()

        if app.config.get("PORTFOLIO_INTERACTIVE"):
            email = str(data.get("email", "")).strip().lower()
            if email != user.email and not email.endswith(("@example.com", "@example.org", "@example.net")):
                return {"message": "Use a fictional email ending in @example.com."}, 400
            data["email"] = email
            data["mobile_no"] = None

        email_exists = User.query.filter_by(email=data["email"]).first()
        mobile_exists = User.query.filter_by(mobile_no=data["mobile_no"]).first()
        username_exists=User.query.filter_by(username=data["username"]).first()

        if email_exists and email_exists.id != user.id:
            return {"message": "Email already exists"}, 400

        if data["mobile_no"] and mobile_exists and mobile_exists.id != user.id:
            return {"message": "Mobile number already exists"}, 400

        if username_exists and username_exists.id != user.id:
            return {"message": "Username already exists"}, 400
        
        user.email = data["email"]
        user.username = data["username"]
        user.mobile_no = data["mobile_no"]
        user.description = data["description"]
        if data.get("password"):
            user.password = hash_password(data["password"])

        db.session.commit()

        return {"message": "Your Profile is updated"}  
    
@app.route("/api/patient/departments/<department>")
@auth_required("token")
@roles_required("patient")
def deaprtment__S(department):
    department_s=Department.query.filter(Department.department_name.ilike(f"%{department}%")).all()
    departments=[{"id":dept.id,"name" : dept.department_name}for dept in department_s]
    return jsonify({
        "departments":departments
    })
        
@app.get("/api/patient/export")
@auth_required("token", "session")
@roles_required("patient")
def export():
    output = StringIO()
    rows = csv.writer(output)
    rows.writerow(["Appointment date", "Doctor", "Diagnosis", "Prescription", "Notes"])
    for appointment in current_user.appointments_as_patient:
        treatment = appointment.treatment
        if appointment.status == "completed" and treatment is not None:
            values = [appointment.doctor.username, treatment.diagnosis,
                      treatment.prescription, treatment.notes]
            fields = []
            for value in values:
                value = value or ""
                if value.lstrip().startswith(("=", "+", "-", "@")):
                    value = "'" + value
                fields.append(value)
            rows.writerow([appointment.date, *fields])

    return Response(
        output.getvalue(), mimetype="text/csv",
        headers={"Content-Disposition": 'attachment; filename="appointment-history.csv"',
                 "Cache-Control": "no-store"},
    )
