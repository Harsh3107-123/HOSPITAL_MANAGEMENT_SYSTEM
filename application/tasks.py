from celery import shared_task
from application.models import User,Appointment,Treatment
import datetime
from datetime import timedelta
from dateutil.relativedelta import relativedelta
import csv
from .utils import format_report
from .mail import send_email
import requests


@shared_task(ignore_results=False,name="download_csv_report")
def csv_report(id):
    user=User.query.get(id)
    csv_file_name=f"hist_{datetime.datetime.now().strftime('%f')}.csv"
    with open(f"static/{csv_file_name}","w",newline="") as csv_file:
        sr_no=1
        hist_csv=csv.writer(csv_file,delimiter=",")
        hist_csv.writerow([
            "Sr No.",
            "user_id",
            "username",
            "consulting_doctor",
            "appointment_date",
            "diagnosis",
            "prescription",
            "medicines and next_visit"
        ])
        
        for appointment in user.appointments_as_patient:
            if appointment.status=="completed":
                treatment=appointment.treatment
                this_detail=[
                    sr_no,
                    user.id,
                    user.username,
                    (User.query.get(appointment.doctor_id)).username,
                    appointment.date,
                    treatment.diagnosis,
                    treatment.prescription,
                    treatment.notes
                ]
                hist_csv.writerow(this_detail)
                sr_no+=1
            
    return csv_file_name

@shared_task(ignore_results=False,name="monthly_report")
def monthly_report():
    appointments=Appointment.query.filter_by(status="completed").all()
    list_appointment=[]
    today = datetime.date.today()
    previous_month_day = today - relativedelta(months=1)

    for appointment in appointments:

        if appointment.date >= previous_month_day:

            appointment_details = {}

            appointment_details["appointment_id"] = appointment.id
            appointment_details["patient_name"] = User.query.get(appointment.patient_id).username
            appointment_details["doctor_name"] = User.query.get(appointment.doctor_id).username
            appointment_details["diagnosis"] = appointment.treatment.diagnosis
            appointment_details["prescription"] = appointment.treatment.prescription
            appointment_details["medicines_and_suggestion"] = appointment.treatment.notes

            list_appointment.append(appointment_details)
    message=format_report("application/templates/mail.html",list_appointment)
    email=(User.query.get(1)).email
    send_email(email,subject="Monthly Appointment Report",message=message)
    return "monthly report send"
    
@shared_task(ignore_results=True,name="daily_remainder")
def appointment_update():

    today = datetime.date.today()

    appointments = Appointment.query.filter_by(
        date=today,
        status="booked"
    ).all()

    header = {"Content-Type": "application/json"}

    if appointments:

        for appointment in appointments:

            patient = User.query.get(appointment.patient_id)

            text = f"Reminder: Hi {patient.username}, your appointment today is from {appointment.start_time.strftime('%H:%M')} - {appointment.end_time.strftime('%H:%M')}."

            requests.post("https://chat.googleapis.com/v1/spaces/AAQA0-jd8iQ/messages?key=AIzaSyDdI0hCZtE6vySjMm-WEfRq3CPzqKqqsHI&token=_8Hseqk4xvCofhR2SOqOq0rwlVIB2Arvt7xbisHmMgE", headers=header, json={"text": text})

    else:

        requests.post(
            "https://chat.googleapis.com/v1/spaces/AAQA0-jd8iQ/messages?key=AIzaSyDdI0hCZtE6vySjMm-WEfRq3CPzqKqqsHI&token=_8Hseqk4xvCofhR2SOqOq0rwlVIB2Arvt7xbisHmMgE",
            headers=header,
            json={"text": "No appointments scheduled for today."}
        )

    return "Daily reminder task completed"