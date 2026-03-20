export default{
    template:
    `
<div class="container-fluid my-4">
    <div class="row">
        <div class="col-md-6 ">
        <h1 class="text-start fw-light mx-4">Welcome {{username}}</h1>
        </div>

        <div class="col-md-6">
                <form class="d-flex" @submit.prevent="search(searchDepartment)">
                    <input 
                        class="form-control me-2" 
                        type="search" 
                        placeholder="Search Department" v-model="searchDepartment">
                    <button  type="submit" class="btn btn-outline-success">
                        Search
                    </button>
                </form>
        </div>
    </div>
    <div class="card shadow-sm mb-4">
        <div class="card-header d-flex justify-content-between align-items-center bg-primary text-white">
            <h4 class="mb-0">Departments</h4>
        </div>

        <div class="card-body" style="max-height:350px; overflow-y:auto;">
            <div v-for="department in departments" :key="department.id" class="card mb-3 shadow-sm">
                <div class="card-body d-flex justify-content-between align-items-center">
                    <h5 class="mb-0">{{department.name}}</h5>
                    <router-link :to="{ name:'patient_department', params:{ id: department.id } }"
                        class="btn btn-primary btn-sm">
                        View
                    </router-link>
                </div>
            </div>

        </div>
    </div>

    <div class="card shadow-sm mb-4">

        <div class="card-header d-flex justify-content-between align-items-center bg-primary text-white">
            <h4 class="mb-0">Upcoming Appointments</h4>
        </div>

        <div class="card-body" style="max-height:350px; overflow-y:auto;">

            <table class="table table-hover table-bordered align-middle text-center">

                <thead class="table-light">
                    <tr>
                        <th>ID</th>
                        <th>doctor</th>
                        <th>date</th>
                        <th>Time</th>
                        <th>Actions</th>
                    </tr>
                </thead>

                <tbody v-if="upcoming_appointments && upcoming_appointments.length">

                    <tr v-for="appointment in upcoming_appointments" :key="appointment.id">

                        <td>{{ appointment.id }}</td>

                        <td>{{ appointment.doctor }}</td>
                        <td>{{appointment.date}}</td>
                        <td>{{appointment.start_time}} -{{appointment.end_time}}</td>

                        <td>

                            <div class="d-flex justify-content-center gap-2">

                                <form @submit.prevent="cancel(appointment.id)">
                                    <button type="submit" class="btn btn-success btn-sm">
                                        cancel
                                    </button>
                                </form>
                            </div>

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
    data(){
        return{
            searchDepartment:"",
            username:"",
            departments:[],
            upcoming_appointments:[]
        }
    },
    mounted(){
        this.loadData()
    },
    methods:{
        loadData(){
            fetch("/api/patient/dashboard",{
                method:"GET",
                headers:{
                    "Authentication-token":localStorage.getItem("auth-token")
                }
            })
            .then(res=>res.json())
            .then(
                (data)=>{
                    this.username=data.patient
                    this.departments=data.departments
                    this.upcoming_appointments=data.upcoming_appointments
                }
            )

        },
        cancel(id){
            fetch(`/api/appointment_cancel/${id}`,
            {
                method:"PUT",
                headers:{
                    "Authentication-token":localStorage.getItem("auth-token"),
                    "Content-Type":"application/json"
                },
            }
            )
            .then(res=>res.json())
            .then((data)=>{alert(data.message)
                this.loadData()
            })
        },
        search(searchDepartment){
            if (!searchDepartment){
                this.loadData()
                return
            }
            else{
                fetch(`/api/patient/departments/${searchDepartment}`,{
                    method:"GET",
                    headers:{
                        "Content-Type":"application/json",
                        "Authentication-token":localStorage.getItem("auth-token")
                    }
                })
                .then(res=>res.json())
                .then((data)=>{
                    this.departments=data.departments
                })

            }
        }
    }
}