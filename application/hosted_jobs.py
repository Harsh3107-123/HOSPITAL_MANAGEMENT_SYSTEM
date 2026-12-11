import os
import smtplib
import ssl
from collections import Counter
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from hmac import compare_digest
from urllib.parse import urlsplit

import requests
from flask import Blueprint, abort, current_app, jsonify, request
from sqlalchemy import text

from .database import db
from .models import Appointment, HostedJobRun


jobs = Blueprint("hosted_jobs", __name__)


def run_once(job, period, deliver):
    if db.engine.dialect.name == "postgresql":
        db.session.execute(text("SELECT pg_advisory_xact_lock(706343)"))
    if db.session.get(HostedJobRun, (job, period)) is not None:
        db.session.rollback()
        return "already sent"
    try:
        deliver()
        db.session.add(HostedJobRun(job=job, period=period))
        db.session.commit()
    except (requests.RequestException, OSError, smtplib.SMTPException) as error:
        db.session.rollback()
        current_app.logger.warning("Delivery failed for %s (%s, code %s)", job, type(error).__name__, getattr(error, "smtp_code", "n/a"))
        return "delivery failed"
    return "sent"


@jobs.before_request
def authorize_job():
    secret = os.getenv("CRON_SECRET")
    supplied = request.headers.get("Authorization", "")
    if not secret or not compare_digest(supplied, f"Bearer {secret}"):
        abort(401)
    if not current_app.config.get("PORTFOLIO_INTERACTIVE"):
        return jsonify(message="Interactive database setup is required."), 503

@jobs.get("/api/cron/hospital")
def send_daily_reminders():
    today = datetime.now(timezone.utc).date()
    results = {}
    webhook = os.getenv("HOSPITAL_REMINDER_WEBHOOK")
    if webhook:
        def remind():
            appointments = Appointment.query.filter_by(date=today, status="booked").all()
            message = f"Hospital portfolio demo: {len(appointments)} sample appointment(s) today."
            if appointments:
                times = sorted(item.start_time.strftime("%H:%M") for item in appointments)
                message += " Times: " + ", ".join(times)
            if urlsplit(webhook).hostname in {"discord.com", "discordapp.com"}:
                payload = {"content": message, "allowed_mentions": {"parse": []}}
            else:
                payload = {"text": message}
            requests.post(webhook, json=payload, timeout=10).raise_for_status()

        results["reminders"] = run_once("reminders", today.isoformat(), remind)
    else:
        results["reminders"] = "delivery destination missing"

    return jsonify(results), 502 if "delivery failed" in results.values() else 200


@jobs.get("/api/cron/hospital-monthly-report")
def send_monthly_report():
    today = datetime.now(timezone.utc).date()
    results = {}
    smtp = {key: os.getenv(f"HOSPITAL_SMTP_{key}") for key in (
        "HOST", "PORT", "USER", "PASSWORD", "FROM", "TO",
    )}
    if all(smtp[key] for key in ("HOST", "USER", "PASSWORD", "FROM", "TO")):
        end = today.replace(day=1)
        start = (end - timedelta(days=1)).replace(day=1)

        def send_report():
            statuses = db.session.query(Appointment.status).filter(
                Appointment.date >= start, Appointment.date < end,
            )
            counts = Counter(status for (status,) in statuses)
            message = EmailMessage()
            message["Subject"] = f"Hospital demo appointment report for {start:%B %Y}"
            message["From"] = smtp["FROM"]
            message["To"] = smtp["TO"]
            message.set_content(
                "Fictional appointment summary\n" +
                "\n".join(f"{name}: {counts[name]}" for name in ("booked", "completed", "cancel"))
            )
            context = ssl.create_default_context()
            port = int(smtp["PORT"] or "587")
            if port == 465:
                mail = smtplib.SMTP_SSL(smtp["HOST"], port, timeout=10, context=context)
            else:
                try:
                    mail = smtplib.SMTP(smtp["HOST"], port, timeout=10)
                    mail.starttls(context=context)
                except smtplib.SMTPServerDisconnected:
                    if smtp["HOST"].lower() != "smtp.gmail.com" or port != 587:
                        raise
                    mail = smtplib.SMTP_SSL(smtp["HOST"], 465, timeout=10, context=context)
            try:
                mail.login(smtp["USER"], smtp["PASSWORD"])
                mail.send_message(message)
                print("SMTP accepted the hospital monthly report", flush=True)
            finally:
                mail.close()

        results["monthly_report"] = run_once("monthly_report", start.isoformat(), send_report)
    else:
        results["monthly_report"] = "email configuration missing"

    return jsonify(results), 502 if "delivery failed" in results.values() else 200
