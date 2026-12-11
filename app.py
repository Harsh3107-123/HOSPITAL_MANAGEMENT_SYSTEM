import os
from datetime import date, time, timedelta
from pathlib import Path
from tempfile import mkdtemp

from flask import Flask, jsonify, request
from application.database import db
from application.models import Appointment, Department, Doctor_Availability, Role, Treatment, User
from application.resources import api
 # from application.resources
from application.config import local_development_config
from flask_security import Security, SQLAlchemyUserDatastore, hash_password
# from werkzeug.security import generate_password_hash
from application.celery_init import celery_init_app
from celery.schedules import crontab
from application.tasks import monthly_report,appointment_update
from flask_cache import cache

DEMO = os.getenv("VERCEL") == "1" or os.getenv("HOSPITAL_DEMO") == "1"


def create_app():
    if DEMO:
        app = Flask(__name__, instance_path=mkdtemp(prefix="hospital-demo-"))
    else:
        app = Flask(__name__)
    app.config.from_object(local_development_config)
    if DEMO:
        database_path = Path(app.instance_path) / "hospital.db"
        app.config.update(
            DEBUG=False,
            SQLALCHEMY_DATABASE_URI=f"sqlite:///{database_path.as_posix()}",
            SECRET_KEY=os.environ["HOSPITAL_SECRET_KEY"],
            SECURITY_PASSWORD_SALT=os.environ["HOSPITAL_PASSWORD_SALT"],
            CACHE_TYPE="NullCache",
            PORTFOLIO_DEMO=True,
        )

        @app.before_request
        def protect_demo_data():
            if request.path == "/api/patient/export" or request.path.startswith("/api/patient/download/"):
                return jsonify(message="Reports are disabled in the portfolio demo."), 403
            if request.method not in {"GET", "HEAD", "OPTIONS"} and request.path != "/api/login":
                return jsonify(message="The portfolio demo uses read-only sample records."), 403

    db.init_app(app)
    api.init_app(app)
    cache.init_app(app)
    datastore = SQLAlchemyUserDatastore(db, User, Role)
    app.security = Security(app, datastore)
    app.app_context().push()
    return app


app = create_app()
if not DEMO:
    celery = celery_init_app(app)
    celery.autodiscover_tasks()
with app.app_context():
    db.create_all()

    app.security.datastore.find_or_create_role(
        name="patient",
        description="A Patient is a registered user of the Hospital Management System who seeks medical consultation or treatment from doctors.",
    )

    app.security.datastore.find_or_create_role(
        name="doctor",
        description="A Doctor is a medical professional registered in the system by the Admin. Doctors provide consultation and treatment to patients through scheduled appointments.",
    )

    app.security.datastore.find_or_create_role(
        name="admin",
        description="The Admin is the highest-privileged user in the system and represents hospital staff responsible for managing the overall hospital operations within the application.",
    )

    db.session.commit()
    
    if not Department.query.first():
        cardiology = Department(
            department_name="Cardiology",
            description="The Cardiology department specializes in diagnosing and treating heart and blood vessel conditions, including heart attacks, hypertension, and arrhythmias."
        )

        orthopedics = Department(
            department_name="Orthopedics",
            description="The Orthopedics department focuses on the musculoskeletal system, treating conditions like fractures, joint disorders, and sports injuries."
        )

        neurology = Department(
            department_name="Neurology",
            description="The Neurology department handles disorders of the nervous system, including brain, spinal cord, and nerve-related diseases such as epilepsy, stroke, and migraines."
        )

        db.session.add_all([cardiology, orthopedics, neurology])
        db.session.commit()
    

    demo_users = {}
    if not app.security.datastore.find_user(email="admin123@gmail.com"):
        demo_users["admin"] = app.security.datastore.create_user(
            email="admin123@gmail.com",
            username="admin123",
            password=hash_password("admin@123"),
            mobile_no="0123456789",
            description="Admin",
            roles=["admin"],
        )

    if not app.security.datastore.find_user(email="patient1@gmail.com"):
        demo_users["patient"] = app.security.datastore.create_user(
            email="patient1@gmail.com",
            username="patient1",
            password=hash_password("patient1@123"),
            mobile_no="1234567890",
            roles=["patient"],
        )

    if not app.security.datastore.find_user(email="doctor1@gmail.com"):
        demo_users["doctor"] = app.security.datastore.create_user(
            email="doctor1@gmail.com",
            username="doctor1",
            password=hash_password("doctor1@123"),
            mobile_no="1233467890",
            department=1,
            description="Dr. Anita Sharma is a Cardiologist with 10 years of experience in treating heart and blood vessel disorders. She consults patients, prescribes medications, and performs routine cardiac checkups.",
            roles=["doctor"],
        )
        
    db.session.commit()

    if DEMO:
        for role, user in demo_users.items():
            user.fs_uniquifier = f"hospital-demo-{role}"
        patient = demo_users["patient"]
        doctor = demo_users["doctor"]
        tomorrow = date.today() + timedelta(days=1)
        db.session.add_all([
            Doctor_Availability(doctor_id=doctor.id, date=tomorrow,
                                starttime=time(10), endtime=time(10, 30), is_available=True),
            Appointment(patient_id=patient.id, doctor_id=doctor.id, date=tomorrow,
                        start_time=time(11), end_time=time(11, 30), visit_type="Demo consultation"),
            Appointment(patient_id=patient.id, doctor_id=doctor.id,
                        date=date.today() - timedelta(days=7), start_time=time(10),
                        end_time=time(10, 30), status="completed", visit_type="Demo checkup",
                        treatment=Treatment(notes="Fictional record for the portfolio demo.")),
        ])
        db.session.commit()


from application.routes import *

if not DEMO:
    @celery.on_after_finalize.connect
    def setup_perodic_tasks(sender,**kwargs):
        sender.add_periodic_task(
            crontab(minute="*/1"),
            monthly_report.s())

        sender.add_periodic_task(
            # crontab(hour=16, minute=7),
            crontab(minute="*/1"),
            appointment_update.s())
    
if __name__ == "__main__":
    app.run(debug=not DEMO)
