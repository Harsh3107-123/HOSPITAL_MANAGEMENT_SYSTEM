import os
from datetime import date, time, timedelta
from pathlib import Path
from tempfile import mkdtemp

from flask import Flask, jsonify, request
from sqlalchemy import text
from application.database import db
from application.models import Appointment, Department, Doctor_Availability, Role, Treatment, User
from application.resources import api
 # from application.resources
from application.config import local_development_config
from flask_security import Security, SQLAlchemyUserDatastore, hash_password, verify_password
# from werkzeug.security import generate_password_hash
from application.celery_init import celery_init_app
from celery.schedules import crontab
from application.tasks import monthly_report,appointment_update
from flask_cache import cache

DEMO = os.getenv("VERCEL") == "1" or os.getenv("HOSPITAL_DEMO") == "1"

DATABASE_URL = os.getenv("HOSPITAL_DATABASE_URL")
ADMIN_PASSWORD = os.getenv("HOSPITAL_ADMIN_PASSWORD")
INTERACTIVE = DEMO and bool(DATABASE_URL and ADMIN_PASSWORD)


def create_app():
    if DEMO:
        app = Flask(__name__, instance_path=mkdtemp(prefix="hospital-demo-"))
    else:
        app = Flask(__name__)
    app.config.from_object(local_development_config)
    if DEMO:
        database_path = Path(app.instance_path) / "hospital.db"
        uri = f"sqlite:///{database_path.as_posix()}"
        if DATABASE_URL:
            uri = DATABASE_URL.replace("postgresql://", "postgresql+psycopg://", 1)
        app.config.update(
            DEBUG=False,
            SQLALCHEMY_DATABASE_URI=uri,
            SQLALCHEMY_ENGINE_OPTIONS={"pool_pre_ping": True},
            PORTFOLIO_INTERACTIVE=INTERACTIVE,
            SECRET_KEY=os.environ["HOSPITAL_SECRET_KEY"],
            SECURITY_PASSWORD_SALT=os.environ["HOSPITAL_PASSWORD_SALT"],
            CACHE_TYPE="NullCache",
            PORTFOLIO_DEMO=True,
        )

        @app.before_request
        def protect_demo_data():
            if INTERACTIVE:
                return None
            if request.path == "/api/patient/export" or request.path.startswith("/api/patient/download/"):
                return jsonify(message="Reports are disabled in the portfolio demo."), 403
            if request.method not in {"GET", "HEAD", "OPTIONS"} and request.path != "/api/login":
                return jsonify(message="The portfolio demo uses read-only sample records."), 403

    db.init_app(app)
    api.init_app(app)
    cache.init_app(app)
    datastore = SQLAlchemyUserDatastore(db, User, Role)
    app.security = Security(app, datastore)
    return app


app = create_app()
if not DEMO:
    celery = celery_init_app(app)
    celery.autodiscover_tasks()
with app.app_context():
    # Serialize schema creation and seeding across serverless cold starts.
    with db.engine.begin() as connection:
        if connection.dialect.name == "postgresql":
            connection.execute(text("SELECT pg_advisory_xact_lock(706341)"))
        db.metadata.create_all(connection)
    if db.engine.dialect.name == "postgresql":
        db.session.execute(text("SELECT pg_advisory_xact_lock(706342)"))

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

    db.session.flush()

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
        db.session.flush()

    demo_users = {}
    admin = app.security.datastore.find_user(email="admin123@gmail.com")
    if INTERACTIVE and admin is not None and not verify_password(ADMIN_PASSWORD, admin.password):
        app.security.datastore.set_uniquifier(admin)
        admin.password = hash_password(ADMIN_PASSWORD)
    if admin is None:
        demo_users["admin"] = app.security.datastore.create_user(
            email="admin123@gmail.com",
            username="admin123",
            password=hash_password(ADMIN_PASSWORD if INTERACTIVE else "admin@123"),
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
        department = Department.query.filter_by(department_name="Cardiology").first()
        if department is None:
            department = Department.query.order_by(Department.id).first()
        demo_users["doctor"] = app.security.datastore.create_user(
            email="doctor1@gmail.com",
            username="doctor1",
            password=hash_password("doctor1@123"),
            mobile_no="1233467890",
            department=department.id,
            description="Dr. Anita Sharma is a Cardiologist with 10 years of experience in treating heart and blood vessel disorders. She consults patients, prescribes medications, and performs routine cardiac checkups.",
            roles=["doctor"],
        )
        
    db.session.flush()

    if DEMO and "patient" in demo_users and "doctor" in demo_users:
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


with app.app_context():
    import application.routes

if DEMO:
    from application.hosted_jobs import jobs

    app.register_blueprint(jobs)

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
