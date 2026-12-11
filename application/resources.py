from flask import current_app as app,jsonify,request
from flask_security import auth_required,roles_required,current_user,roles_accepted
from flask_restful import Api,reqparse,Resource
from .models import Appointment,User,Treatment,Doctor_Availability,Department
from .database import db
from datetime import datetime,timedelta,date,time
from .utils import roles
from flask_security import hash_password
from flask_cache import cache


api=Api()

parser=reqparse.RequestParser()
parser.add_argument("visit_type")
parser.add_argument("test_done")
parser.add_argument("diagnosis")
parser.add_argument("prescription")
parser.add_argument("medicines")
parser.add_argument("doctor_id")


class Doctor(Resource):
    @auth_required("token")
    @roles_required("doctor")
    
    def get(self):
        doc=current_user
        upcoming_assigned_appointments=Appointment.query.filter_by(doctor_id=current_user.id,status="booked").all()
        if len(upcoming_assigned_appointments):
            upcoming_appointments=[]
            assigned_patient_id=set()
            assigned_patients=[]
            for appoint in upcoming_assigned_appointments:
                if (appoint.date>=datetime.now().date()):
                    dict_appointment={}
                    dict_appointment["id"]=appoint.id
                    dict_appointment["patient_name"]=(User.query.get(appoint.patient_id)).username 
                    assigned_patient_id.add(appoint.patient_id)
                    
                    dict_appointment["date"]=str(appoint.date)
                    dict_appointment["starttime"]=str(appoint.start_time)
                    dict_appointment["endtime"]=str(appoint.end_time)
                    upcoming_appointments.append(dict_appointment)
                
            for i in assigned_patient_id:
                assign={"id":"","patient_name":""}
                assign["id"]=i
                assign["patient_name"]=(User.query.get(i)).username 
                assigned_patients.append(assign)   
                         
            return {
                "doctor":doc.username,
                "assigned_patients":assigned_patients,
                "upcoming_appointments":upcoming_appointments
            }
        else:
            return {
                "doctor":doc.username,

                "message":"There are no Appointments and patient assigned to you"
                }
        
    @auth_required("token")
    @roles_required("doctor")
    
    def put(self,appointment_id):
        appointment = Appointment.query.filter_by(id=appointment_id, doctor_id=current_user.id).with_for_update().first()
        if appointment is None:
            return {"message": "Appointment unavailable."}, 404
        data=request.get_json()
        if data["message"]=="completed":
            appointment.status="completed"
        elif data["message"]=="cancel":
            appointment.status="cancel"
            slot = Doctor_Availability.query.filter_by(
                doctor_id=appointment.doctor_id, date=appointment.date,
                starttime=appointment.start_time, endtime=appointment.end_time,
            ).with_for_update().first()
            if slot is not None:
                slot.is_booked = False
            if appointment.treatment is not None:
                db.session.delete(appointment.treatment)

        db.session.commit()
        return {"message":"status is updated successfully"}
    
class Doctor_patient(Resource):
    @auth_required("token")
    @roles_required("doctor")
     
    def put(self,appointment_id):
        args=parser.parse_args()
        appointment = Appointment.query.filter_by(id=appointment_id, doctor_id=current_user.id).with_for_update().first()
        if appointment is None:
            return {"message": "Appointment unavailable."}, 404
        appointment.visit_type=args["visit_type"]
        treatment = appointment.treatment
        if treatment is None:
            treatment = Treatment(appointment=appointment)
            db.session.add(treatment)
        treatment.test_done=args["test_done"]
        treatment.diagnosis=args["diagnosis"]
        treatment.prescription=args["prescription"]
        treatment.notes=args["medicines"]
        db.session.commit()
        return {"message":"patient history has successfully updated"}
    
    @auth_required("token")
    @roles_required("doctor")
     
    def get(self,patient_id):
        appointments=Appointment.query.filter_by(patient_id=patient_id, doctor_id=current_user.id, status="completed").all()
        all_hist=[]
        hist={"id":"","visit_type":"","test_done":"","diagnosis":"","prescription":"","notes":""}
        if appointments:
            for appointment in appointments:
                treatment=appointment.treatment
                hist = {
                "id": appointment.id,
                "visit_type": appointment.visit_type,
                "test_done": treatment.test_done ,
                "diagnosis": treatment.diagnosis,
                "prescription": treatment.prescription,
                "notes": treatment.notes
                    }
                all_hist.append(hist)
            return all_hist
        return {"message":"no past records"}
        
class Doctor_Available(Resource):
    
    @auth_required("token")
    @roles_required("doctor")
    @cache.cached(timeout=300, key_prefix=lambda: f"doctor_slots_{current_user.id}")
    def get(self):
        today = date.today()
        result = []
        for i in range(7):
            current_day = today + timedelta(days=i)
            slots = Doctor_Availability.query.filter_by(
                doctor_id=current_user.id,
                date=current_day
            ).all()
            if not slots:
                ranges = [
                    (time(10,0), time(14,0)),
                    (time(16,0), time(20,0))
                ]
                for start,end in ranges:
                    current = datetime.combine(current_day,start)
                    while current.time() < end:
                        next_hour = (current + timedelta(hours=1)).time()
                        slot = Doctor_Availability(
                            doctor_id=current_user.id,
                            date=current_day,
                            starttime=current.time(),
                            endtime=next_hour
                        )
                        db.session.add(slot)
                        current += timedelta(hours=1)
            db.session.commit()

        slots = Doctor_Availability.query.filter(
            Doctor_Availability.doctor_id == current_user.id,
            Doctor_Availability.date >= today,
            Doctor_Availability.date <= today + timedelta(days=6)
        ).all()

        for s in slots:

            result.append({
                "id": s.id,
                "date": s.date.strftime("%Y-%m-%d"),
                "start": s.starttime.strftime("%H:%M"),
                "end": s.endtime.strftime("%H:%M"),
                "available": s.is_available,
                "booked": s.is_booked
            })

        return result
        
    @auth_required("token")
    @roles_required("doctor")
    def post(self):
        data = request.get_json()

        for slot in data:

            db_slot = Doctor_Availability.query.get(slot["id"])

            if db_slot and db_slot.doctor_id == current_user.id:
                db_slot.is_available = slot["available"]

        db.session.commit()
        cache.delete(f"doctor_slots_{current_user.id}")
        return {"message":"Availability updated successfully"}
    
    
class Admin(Resource):

    @auth_required("token")
    @roles_required("admin")
    def get(self):
        admin=current_user
        registered_doctors = []
        registered_patient = []

        users = User.query.all()

        for user in users:
            roles_list = roles(user.roles)

            if "patient" in roles_list:
                registered_patient.append({
                    "id":user.id,
                    "name": user.username,
                    "is_active": user.active
                })

            elif "doctor" in roles_list:
                registered_doctors.append({
                    "id":user.id,
                    "name": user.username,
                    "is_active": user.active
                })

        upcoming_appointments = []

        for appt in Appointment.query.filter_by(status="booked").all():
            doctor = User.query.get(appt.doctor_id)
            patient = User.query.get(appt.patient_id)
            dept = Department.query.get(doctor.department)
            upcoming_appointments.append({
                "id": appt.id,
                "patient_id":appt.patient_id,
                "patient": patient.username,
                "doctor": doctor.username,
                "department": dept.department_name if dept else None
            })
        return {
            "admin":admin.username,
            "registered_doctors": registered_doctors,
            "registered_patients": registered_patient,
            "upcoming_appointments": upcoming_appointments
        }
        
    @auth_required("token")
    @roles_required("admin")  
    def delete(self,id):
        user=User.query.get(id)
        db.session.delete(user)
        db.session.commit()
        return {
            "message":"delete operation is successfull"
        }
    
    @auth_required("token")
    @roles_required("admin")  
    def put(self,id):
        user=User.query.get(id)
        if user.active:
            user.active=False
            db.session.commit()
            return {
                "message":"User is blacklisted"
            }
        else:
            user.active=True
            db.session.commit()
            return {
                "message":"User is remove from blacklist"
            }
            
    @auth_required("token")
    @roles_required("admin")  
    def post(self):
        credentials=request.get_json()
        if not app.security.datastore.find_user(email=credentials["email"]):
            app.security.datastore.create_user(email=credentials["email"],
            username=credentials["username"],password=hash_password(credentials["password"]),mobile_no=credentials["mobile_no"],roles=["doctor"],description=credentials["description"],department=credentials["department"])
            db.session.commit()
            return {
        "message":"Doctor has registered successfully"},201
        return {
            "message":"registeration unsucessfull"
        },400


class Admin_patient(Resource):
    # patient_hist 
    @auth_required("token")
    @roles_accepted("admin","doctor")     
    def get(self,patient_id):
        appointments=Appointment.query.filter_by(patient_id=patient_id,status="completed").all()
        all_hist=[]
        hist={"id":"","visit_type":"","test_done":"","diagnosis":"","prescription":"","notes":""}
        if appointments:
            for appointment in appointments:
                hist["id"]=appointment.id
                hist["visit_type"]=appointment.visit_type
                treatment=appointment.treatment
                hist["test_done"]=treatment.test_done
                hist["diagnosis"]=treatment.diagnosis
                hist["prescription"]=treatment.prescription
                hist["notes"]=treatment.notes
                all_hist.append(hist)
            return {"all_hist":all_hist,
                    "patient":(User.query.get(patient_id)).username}
                
        return {"message":"no past records"}     

        

class Admin_Edit_patient(Resource):
    @auth_required("token")
    @roles_required("admin")     
    def get(self,patient_id):
        user=User.query.get(patient_id)
        user_details={
            "username":user.username,
            "description":user.description if user.description else "no description is currently present",
            "mobile_no":user.mobile_no,
            "email":user.email
        }
        return user_details
    
    @auth_required("token")
    @roles_required("admin") 
    def put(self, patient_id):

        user = User.query.get(patient_id)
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

        return {"message": "Patient is successfully updated"}
    
class Admin_edit_doctor(Resource):
    @auth_required("token")
    @roles_required("admin") 
    def get(self,doctor_id):
        user=User.query.get(doctor_id)
        if user.department:
            department_name=(Department.query.get(user.department)).department_name
        else:
            department_name=""
        user_details={
            "username":user.username,
            "description":user.description if user.description else "no description is currently present",
            "mobile_no":user.mobile_no,
            "email":user.email,
            "department":department_name
        }
        departments=[]
        for department in Department.query.all():
            departments.append(department.department_name)
            
        return {"user_details":user_details,"department":departments}
    
    @auth_required("token")
    @roles_required("admin")
    def put(self,doctor_id):
        user = User.query.get(doctor_id)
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
        user.department=(Department.query.filter_by(department_name=data["department"]).first()).id
        if data.get("password"):
            user.password = hash_password(data["password"])

        db.session.commit()

        return {"message": "Doctor is successfully updated"}    
    
    
    @auth_required("token")
    @roles_required("admin")    
    def post(self):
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
        
        user=app.security.datastore.create_user(email=data["email"],username=data["username"],
                  mobile_no=data["mobile_no"],description=data["description"],department=(Department.query.filter_by(department_name=data["department"]).first()).id,password=hash_password(data["password"]),roles=["doctor"])
        
        db.session.commit()

        return {"message": "doctor is successfully created"} 

class Department_list(Resource):

    @auth_required("token")
    @roles_required("admin")
    def get(self):

        department_s = Department.query.all()

        department = []
        for departmen_t in department_s:
            department.append(departmen_t.department_name)

        return department
    
class DepartmentAdmin(Resource):
    method_decorators = [roles_required("admin"), auth_required("token")]

    def get(self):
        items = Department.query.order_by(Department.department_name).all()
        return [{"id": item.id, "name": item.department_name, "description": item.description}
                for item in items]

    def post(self):
        return self.save(Department())

    def put(self, department_id):
        department = db.session.get(Department, department_id)
        if department is None:
            return {"message": "Department not found."}, 404
        return self.save(department)

    def delete(self, department_id):
        department = db.session.get(Department, department_id)
        if department is None:
            return {"message": "Department not found."}, 404
        if department.doctors:
            return {"message": "Move doctors to another department first."}, 409
        db.session.delete(department)
        db.session.commit()
        return {"message": "Department deleted."}

    def save(self, department):
        data = request.get_json(silent=True) or {}
        name = str(data.get("name", "")).strip()
        description = str(data.get("description", "")).strip()
        if not name or not description:
            return {"message": "Enter a department name and description."}, 400
        existing = Department.query.filter(db.func.lower(Department.department_name) == name.lower()).first()
        if existing is not None and existing.id != department.id:
            return {"message": "That department name is already used."}, 409
        department.department_name = name
        department.description = description
        db.session.add(department)
        db.session.commit()
        return {"message": "Department saved."}


api.add_resource(DepartmentAdmin, "/api/admin/manage_departments",
                 "/api/admin/manage_departments/<int:department_id>")

api.add_resource(Doctor,"/api/doctor/get","/api/post/doctor_availability","/api/doctor/put_status/<int:appointment_id>")

api.add_resource(Doctor_patient,"/api/put/<int:appointment_id>","/api/get/patient_history/<int:patient_id>")

api.add_resource(Doctor_Available,"/api/doctor/availability","/api/doctor/post_availability")
api.add_resource(Admin,"/api/admin/get","/api/admin/delete/<int:id>","/api/admin/put/<int:id>","/api/admin/post")

api.add_resource(Admin_patient,"/api/admin/get_patient_hist/<int:patient_id>")

api.add_resource(Admin_Edit_patient,"/api/admin_edit_patient/get/<int:patient_id>","/api/admin/put_edit_patient/<int:patient_id>")

api.add_resource(Admin_edit_doctor,"/api/admin_edit_doctor/get/<int:doctor_id>","/api/admin/put_edit_doctor/<int:doctor_id>","/api/admin/post_add_doctor")

api.add_resource(Department_list,"/api/admin/departments")
class Patient_Search(Resource):
    @auth_required("token")
    @roles_required("admin")
    @cache.cached(timeout=120,key_prefix=lambda: f"patient_search_{request.view_args['patientname']}")    
    def get(self,patientname):
        patients=User.query.filter(User.username.ilike(f"%{patientname}%")).all()
        registered_patients = []
        for user in patients:
            if "patient" in roles(user.roles):
                registered_patients.append({
                    "id":user.id,
                    "name": user.username,
                    "is_active": user.active
                })
        return {"registered_patients":registered_patients}
    
class Doctor_Search(Resource):
    @auth_required("token")
    @roles_required("admin")
    @cache.cached(timeout=120, key_prefix=lambda: f"patient_search_{request.view_args['doctorname']}")
    def get(self,doctorname):
        patients=User.query.filter(User.username.ilike(f"%{doctorname}%")).all()
        registered_doctors= []
        for user in patients:
            if "doctor" in roles(user.roles):
                registered_doctors.append({
                    "id":user.id,
                    "name": user.username,
                    "is_active": user.active
                })
        return {"registered_doctors":registered_doctors}
    
api.add_resource(Patient_Search,"/api/admin/search_patient/<patientname>")
api.add_resource(Doctor_Search,"/api/admin/search_doctor/<doctorname>")