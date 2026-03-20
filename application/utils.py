from .models import *
from jinja2 import Template


def appointment(id,_status):
    _appointments=[]
    for appointments in Appointment.query.filter_by(patient_id=id,status=_status).all():
        appointment={"id":"","doctor":"","department":"","start_time":"","end_time":"","date":""}
        appointment["id"]=appointments.id
        doctor=User.query.get(appointments.doctor_id)
        appointment["doctor"]=doctor.username
        if doctor.department:
            appointment["department"]=Department.query.get(doctor.department).department_name
        else:
            appointment["department"]="admin will update it soon"
        appointment["start_time"]=appointments.start_time.strftime("%H:%M")
        appointment["end_time"]=appointments.end_time.strftime("%H:%M")
        appointment["date"]=appointments.date.strftime("%Y-%m-%d")
        _appointments.append(appointment) 
    return _appointments

def roles(userroles):
    roles_list=[]
    for userrole in userroles:
        roles_list.append((Role.query.get(userrole.id)).name)
    return roles_list

# Function to generate a formatted report using a Jinja2 HTML template
def format_report(html_template, data):

    # Open the HTML template file
    with open(html_template) as file:

        # Read the template content and create a Jinja2 Template object
        template = Template(file.read())

        # Render the template by passing dynamic data
        # The data will replace placeholders inside the HTML template
        return template.render(data=data)