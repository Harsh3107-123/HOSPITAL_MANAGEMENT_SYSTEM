export default{
    template:
    `
<div class="container-fluid my-4">
<h1 class="text-start fw-light mx-4">Welcome {{username}}</h1>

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
            doctors:[],
            patients:[],
            appointments:[],
            message:"",
        }
        

    },
    mounted(){
        this.loaddata()
    },
    methods:{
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