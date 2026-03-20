## patient based routes
-  /api/patient/dashboard   [method:GET]
-  /api/patient/dashboard/history [method:GET]
-  /api/patient/department_details/<int:dept-id> [method:GET]
-  /api/patient/department_details/doctor_details/<int:doct-id> [method:GET]
-  /api/patient/department_details/doctor_availability/<int:doct-id> [method:[GET,POST]]
-  /api/patient/doctor_availability/book [method:POST]


## doctor api
- /api/doctor/dashboard [method:GET]
- /api/doctor/update [method:PUT]
- /api/doctor/history [method:GET]
- /api/doctor/availabity[method:POST]

## admin api
- /api/admin/dashboard [method:GET]
- /api/admin/add_doctor [method:POST]
- /api/admin/patient_history[method:GET]





