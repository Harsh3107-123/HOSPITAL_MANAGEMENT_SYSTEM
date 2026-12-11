from flask_security import UserMixin,RoleMixin
from .database import db
from datetime import datetime

class User(db.Model,UserMixin):
    __tablename__="user"
    id=db.Column(db.Integer,primary_key=True)
    username=db.Column(db.String,nullable=False,unique=True)
    email=db.Column(db.String,nullable=False,unique=True)
    password=db.Column(db.String,nullable=False)
    mobile_no=db.Column(db.String,unique=True)
    active=db.Column(db.Boolean,default=True,nullable=False)
    fs_uniquifier=db.Column(db.String,nullable=False,unique=True)
    roles=db.relationship("Role",backref="users",secondary="userrole")
    description=db.Column(db.String,nullable=False,default="Basically User")
    department=db.Column(db.Integer,db.ForeignKey("department.id"),nullable=True)
    
    appointments_as_patient = db.relationship("Appointment",
        foreign_keys="Appointment.patient_id",
        backref="patient",
        cascade="all,delete-orphan"
        )

    appointments_as_doctor = db.relationship(
        "Appointment",
        foreign_keys="Appointment.doctor_id",
        backref="doctor",
        cascade="all,delete-orphan"
    )
    
class Role(db.Model,RoleMixin):
    __tablename__="role"
    id=db.Column(db.Integer,primary_key=True)
    name=db.Column(db.String,nullable=False,unique=True)
    description=db.Column(db.String)
    
class UserRole(db.Model):
    __tablename__="userrole"
    id=db.Column(db.Integer,primary_key=True)
    role_id=db.Column(db.Integer,db.ForeignKey("role.id"),nullable=False)
    user_id=db.Column(db.Integer,db.ForeignKey("user.id"),nullable=False)
    
class Appointment(db.Model):
    __tablename__="appointment"
    id=db.Column(db.Integer,primary_key=True)
    patient_id=db.Column(db.Integer,db.ForeignKey("user.id"),nullable=False)
    doctor_id=db.Column(db.Integer,db.ForeignKey("user.id"),nullable=False)
    visit_type=db.Column(db.String,default="Yet to be updated")
    date=db.Column(db.Date,nullable=False)
    start_time=db.Column(db.Time,nullable=False)
    end_time=db.Column(db.Time,nullable=False)
    status=db.Column(db.String,nullable=False,default="booked")#booked,completed,cancel
    treatment=db.relationship("Treatment",backref="appointment",uselist=False,cascade="all,delete-orphan")
    
    
class Treatment(db.Model):
    __tablename__="treatment"
    id=db.Column(db.Integer,primary_key=True)
    appointment_id=db.Column(db.Integer,db.ForeignKey("appointment.id"),nullable=False)
    test_done=db.Column(db.String,nullable=True,default="yet to be updated by doctor")
    diagnosis=db.Column(db.String,nullable=True,default="yet to be updated by doctor")
    prescription=db.Column(db.String,nullable=True,default="yet to be updated by doctor")
    notes=db.Column(db.String,nullable=True,default="yet to be updated by doctor")
    
class Department(db.Model):
    __tablename__="department"
    id=db.Column(db.Integer,primary_key=True)
    department_name=db.Column(db.String,nullable=False)
    description=db.Column(db.String,nullable=False)
    doctors=db.relationship("User",backref="user.id")
    
class Doctor_Availability(db.Model):
    __tablename__="doctor_availability"
    id=db.Column(db.Integer,primary_key=True)
    doctor_id=db.Column(db.Integer,db.ForeignKey("user.id"),nullable=False)
    date=db.Column(db.Date,nullable=False)
    starttime=db.Column(db.Time,nullable=False)
    endtime=db.Column(db.Time,nullable=False)
    is_available=db.Column(db.Boolean,default=False)
    is_booked=db.Column(db.Boolean,default=False)


class HostedJobRun(db.Model):
    __tablename__ = "hosted_job_run"
    job = db.Column(db.String, primary_key=True)
    period = db.Column(db.String, primary_key=True)
