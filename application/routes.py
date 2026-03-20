from flask import current_app as app , jsonify,request,render_template,send_from_directory
from application.database import db
from flask_security import hash_password,auth_required,roles_required,current_user,verify_password,login_user
from application.models import *
from .utils import appointment,roles
from datetime import datetime,timedelta
# from werkzeug.security import generate_password_hash,check_password_hash
from application.tasks import csv_report
from celery.result import AsyncResult

@app.route("/",methods=["GET"])
def home():
    return render_template("index.html")

#the thing here is that we need to only post as the get request will be handled by VUE
@app.post("/api/register_patient")
def create_user():
    credentials=request.get_json()
    if not app.security.datastore.find_user(email=credentials["email"]) and not app.security.datastore.find_user(mobile_no=credentials["mobile_no"]) and not app.security.datastore.find_user(username=credentials["username"]) :
        if len(credentials["password"])>=8:
            app.security.datastore.create_user(email=credentials["email"],
            username=credentials["username"],password=hash_password(credentials["password"]),mobile_no=credentials["mobile_no"],roles=["patient"]);db.session.commit()
            return jsonify({
        "message":"You have successfully registered as patient"}),201
        else:
            return jsonify({"message":"Password must be at least 8 characters"}),400
    return jsonify({
        "message":"registeration unsucessfull , you are already registered or username already used or same mobile_no"
    }),400
        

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
    appointment=Appointment.query.get(appoint_id)
    appointment.status="cancel"
    date=Doctor_Availability.query.filter_by(date=appointment.date,starttime=appointment.start_time,endtime=appointment.end_time).first()
    date.is_booked=False
    db.session.commit()
    db.session.delete(appointment.treatment)
    db.session.commit()
    return jsonify({
        "message":"appointment is successfully cancelled"
    })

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
        data = request.get_json()
        date = datetime.strptime(data["date"], "%Y-%m-%d").date()
        start = datetime.strptime(data["start_time"], "%H:%M")
        end = start + timedelta(hours=1)
        appointment = Appointment(
            patient_id=current_user.id,
            doctor_id=doct_id,
            date=date,
            start_time=start.time(),
            end_time=end.time(),
            status="booked"
        )
        
        db.session.add(appointment)
        db.session.commit()
        date=Doctor_Availability.query.filter_by(date=date,starttime=start.time(),endtime=end.time()).first()
        date.is_booked=True

        treatment = Treatment(appointment_id=appointment.id)
        db.session.add(treatment)
        db.session.commit()

        return jsonify({
            "message": "Appointment book successfully"
        }), 200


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

        email_exists = User.query.filter_by(email=data["email"]).first()
        mobile_exists = User.query.filter_by(mobile_no=data["mobile_no"]).first()
        username_exists=User.query.filter_by(username=data["username"]).first()

        if email_exists and email_exists.id != user.id:
            return {"message": "Email already exists"}, 400

        if mobile_exists and mobile_exists.id != user.id:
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
        
@app.route("/api/patient/export")
# @auth_required("auth-token")
# @roles_required("patient")
def export():
    id=current_user.id
    result=csv_report.delay(id)
    return jsonify({
        "id":result.id,
        "status":"started"
    })
    
@app.route("/api/patient/download/<id>")
def export_csv(id):
    result=AsyncResult(id)
    if not result.ready():
        return jsonify({
            "status":"processing"
        })
        
    if result.result == None:
        return jsonify({
            "status":"failed"
        })
    return send_from_directory("static",result.result)
    