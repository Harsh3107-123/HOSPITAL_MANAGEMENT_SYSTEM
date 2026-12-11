export default{
    template:
    `
<div class="container-fluid my-4">
<h1 class="text-start fw-light mx-4">Welcome {{username}}</h1>

        <section class="card p-3 mb-4">
            <h2 class="h5">Departments</h2>
            <ul class="list-group list-group-flush mb-3">
                <li v-for="item in departments" :key="item.id" class="list-group-item">
                    <strong>{{ item.name }}</strong> — {{ item.description }}
                    <button type="button" class="btn btn-sm btn-outline-primary ms-2"
                        @click="department = Object.assign({}, item)">Edit</button>
                    <button type="button" class="btn btn-sm btn-outline-danger ms-2"
                        @click="deleteDepartment(item)">Delete</button>
                </li>
            </ul>
            <form class="row g-2" @submit.prevent="saveDepartment">
                <div class="col-md-4">
                    <label class="form-label" for="department-name">Department name</label>
                    <input id="department-name" class="form-control" required v-model.trim="department.name">
                </div>
                <div class="col-md-5">
                    <label class="form-label" for="department-description">Description</label>
                    <input id="department-description" class="form-control" required v-model.trim="department.description">
                </div>
                <div class="col-md-3 align-self-end">
                    <button class="btn btn-primary">{{ department.id ? "Save changes" : "Add department" }}</button>
                    <button v-if="department.id" type="button" class="btn btn-link"
                        @click="resetDepartment">Cancel</button>
                </div>
            </form>
            <p v-if="departmentMessage" class="mt-2 mb-0" role="status">{{ departmentMessage }}</p>
        </section>

        <div class="row mb-4">

            <div class="col-md-6">
                <form class="d-flex">
                    <input 
                        class="form-control me-2" 
                        type="search" 
                        placeholder="Search Doctor" v-model="searchDoctor">
                    <button  @click="doctor(searchDoctor)"class="btn btn-outline-success">
                        Search
                    </button>
                </form>
            </div>

            <div class="col-md-6">
                <form class="d-flex">
                    <input 
                        class="form-control me-2" 
                        type="search" 
                        placeholder="Search Patient" v-model="searchPatient">
                    <button @click="patient(searchPatient)" class="btn btn-outline-success">
                        Search
                    </button>
                </form>
            </div>

        </div>
    <div class="card shadow-sm mb-4">
        <div class="card-header d-flex justify-content-between align-items-center bg-primary text-white">

            <h4 class="mb-0">Registered Doctors</h4>

            <router-link to="/admin/post_add_doctor" class="btn btn-light   btn-sm">
                Add Doctor
            </router-link>

        </div>
                <div class="card-body" style="max-height: 350px; overflow-y: auto;">
            <div v-for="doctor in doctors" :key="doctor.id" class="card mb-3 border-0 shadow-sm">
                <div class="card-body d-flex justify-content-between align-items-center">
                    <h5 class="mb-0">{{doctor.name}}</h5>
                    <div class="d-flex gap-2">
                        <router-link :to="{name:'admin_edit_doctor',params:{id:doctor.id}}" class="btn btn-warning btn-sm">
                            Edit
                        </router-link>

                        <button @click="deleteuser(doctor.id)"class="btn btn-danger btn-sm">
                            Delete
                        </button>

                        <button v-if="doctor.is_active" class="btn btn-dark btn-sm" @click="black_white(doctor.id)">
                            Blacklist
                        </button>

                        <button v-else class="btn btn-success btn-sm"
                        @click="black_white(doctor.id)">
                            Whitelist
                        </button>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <div class="card shadow-sm mb-4">
        <div class="card-header bg-primary text-white">
            <h4 class="mb-0">Registered Patients</h4>
        </div>
        <div class="card-body" style="max-height: 350px; overflow-y: auto;">
            <div v-for="patient in patients" :key="patient.id" class="card mb-3 border-0 shadow-sm">
                <div class="card-body d-flex justify-content-between align-items-center">
                    <h5 class="mb-0">{{patient.name}}</h5>
                    <div class="d-flex gap-2">
                    <router-link 
                        :to="{ name: 'edit_patient', params: { id: patient.id } }" 
                        class="btn btn-warning btn-sm">
                        Edit
                    </router-link>

                        <button @click="deleteuser(patient.id)" class="btn btn-danger btn-sm">
                            Delete
                        </button>

                        <button v-if="patient.is_active" class="btn btn-dark btn-sm"
                        @click="black_white(patient.id)">
                            Blacklist
                        </button>

                        <button v-else class="btn btn-success btn-sm" @click="black_white(patient.id)">
                            Whitelist
                        </button>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <div class="card shadow-sm">
        <div class="card-header bg-dark text-white">
            <h4 class="mb-0">Upcoming Appointments</h4>

        </div>
        <div class="card-body">
            <table class="table table-hover table-bordered align-middle text-center">
                <thead class="table-light">
                    <tr>
                        <th>ID</th>
                        <th>Patient</th>
                        <th>Doctor</th>
                        <th>Department</th>
                        <th>Action</th>
                    </tr>
                </thead> 
                <tbody v-if="appointments && appointments.length">
                    <tr v-for="appointment in appointments" :key="appointment.id">

                        <td>{{ appointment.id }}</td>
                        <td>{{ appointment.patient }}</td>
                        <td>{{ appointment.doctor }}</td>
                        <td>{{ appointment.department }}</td>

                        <td>

                            <router-link :to="{ name:'admin_patient_hist', params:{ id: appointment.patient_id } }" class="btn btn-primary btn-sm">
                                View
                            </router-link>
                        </td>

                    </tr>
                </tbody>
                <tbody v-else>
                <tr>
                <td colspan="5" class="text-center">
                No upcoming appointment
                </td>
                </tr>
                </tbody>
            </table>
        </div>

    </div>

</div>

    `,
    data:function(){
        return {
            searchDoctor:"",
            searchPatient:"",
            username:"",
            departments: [],
            department: {name: "", description: ""},
            departmentMessage: "",
            doctors:[],
            patients:[],
            appointments:[],
            message:"",
        }
        

    },
    mounted(){
        this.loaddata()
        this.loadDepartments()
    },
    methods:{
        async departmentRequest(method, id, data) {
            const path = "/api/admin/manage_departments" + (id ? "/" + id : "")
            const response = await fetch(path, {
                method,
                headers: {
                    "Content-Type": "application/json",
                    "Authentication-token": localStorage.getItem("auth-token")
                },
                body: data ? JSON.stringify(data) : undefined
            })
            const result = await response.json()
            if (!response.ok) throw new Error(result.message || "Department request failed.")
            return result
        },
        async loadDepartments() {
            try {
                this.departments = await this.departmentRequest("GET")
            } catch (error) {
                this.departmentMessage = error.message
            }
        },
        resetDepartment() {
            this.department = {name: "", description: ""}
        },
        async saveDepartment() {
            try {
                const {id, name, description} = this.department
                const result = await this.departmentRequest(id ? "PUT" : "POST", id, {name, description})
                this.departmentMessage = result.message
                this.resetDepartment()
                await this.loadDepartments()
            } catch (error) {
                this.departmentMessage = error.message
            }
        },
        async deleteDepartment(item) {
            if (!window.confirm("Delete " + item.name + "?")) return
            try {
                const result = await this.departmentRequest("DELETE", item.id)
                this.departmentMessage = result.message
                this.resetDepartment()
                await this.loadDepartments()
            } catch (error) {
                this.departmentMessage = error.message
            }
        },
        loaddata(){
            fetch("/api/admin/get",
                {
                    method:"GET",
                    headers:{
                        "Content-Type":"application/json",
                        "Authentication-token":localStorage.getItem("auth-token")
                    },

                }
            ).then(res=>res.json())
            .then((data)=>{
                this.username=data.admin
                this.doctors=data["registered_doctors"]
                this.patients=
                data["registered_patients"]
                this.appointments=data["upcoming_appointments"]
            }
            )
        },
        deleteuser(id){
            fetch(`/api/admin/delete/${id}`,{
                method:"DELETE",
                headers:
                {
                    "Content-Type": "application/json",
                    "Authentication-token": localStorage.getItem("auth-token")
                }
            })
            .then(res=>res.json())
            .then((data)=>{
                this.message=data["message"]
                alert(this.message)
                this.loaddata()
            }
            )
        },
        black_white(id){
            fetch(`/api/admin/put/${id}`,
                {
                    method:"PUT",
                    headers:{
                        "Content-type":"application/json",
                        "Authentication-token":localStorage.getItem("auth-token")
                    }
                }
            )
            .then(res=>res.json())
            .then((data)=>{this.message=data.message
                this.loaddata()}
            )
        },
        patient(searchPatient){
            if (!searchPatient){
                this.loaddata()
                return
            }
            else{
                fetch(`/api/admin/search_patient/${searchPatient}`,{
                        method:"GET",
                        headers:{
                            "Content-Type":"application/json",
                            "Authentication-token":localStorage.getItem("auth-token")
                        },

                    })
                .then(res=>res.json())
                .then((data)=>{
                    this.patients=data.registered_patients
                })
            }
        },

        doctor(searchDoctor){
            if(!searchDoctor){
                this.loaddata()
                return
            }
            else{
                fetch(`/api/admin/search_doctor/${searchDoctor}`,{
                        method:"GET",
                        headers:{
                            "Content-Type":"application/json",
                            "Authentication-token":localStorage.getItem("auth-token")
                        },

                    })
                .then(res=>res.json())
                .then((data)=>{
                    this.doctors=data.registered_doctors
                })
            }
        }
    }
}