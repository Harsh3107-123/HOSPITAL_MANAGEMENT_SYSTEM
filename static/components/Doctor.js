export default{
    template:
    `
<div class="container-fluid my-4">
<h1 class="text-start fw-light mx-4">Welcome {{username}}</h1>

<div class="card shadow-sm mb-4">

    <div class="card-header d-flex justify-content-between align-items-center bg-primary text-white">
        <h4 class="mb-0">Upcoming Appointments</h4>
    </div>

    <div class="card-body" style="max-height:350px; overflow-y:auto;">

        <table class="table table-hover table-bordered align-middle text-center">

            <thead class="table-light">
                <tr>
                    <th>ID</th>
                    <th>Patient</th>
                    <th>Date</th>
                    <th>Time</th>
                    <th>Update patient History</th>
                    <th>Actions</th>
                </tr>
            </thead>

            <tbody v-if="upcoming_appointments && upcoming_appointments.length">

                <tr v-for="appointment in upcoming_appointments" :key="appointment.id">

                    <td>{{ appointment.id }}</td>
                    <td>{{ appointment.patient_name }}</td>
                    <td>{{ appointment.date }}</td>
                    <td>{{ appointment.starttime.substring(0,5) }} - {{ appointment.endtime.substring(0,5) }}</td>

                    <td>
                        <router-link :to="{name:'update_history',params:{id:appointment.id}}" class="btn btn-primary btn-sm">
                            Update
                        </router-link>
                    </td>

                    <td>
                        <div class="d-flex justify-content-center gap-2">

                            <form @submit.prevent="complete_cancel(appointment.id,'completed')">
                                <button type="submit" class="btn btn-success btn-sm">
                                    Complete
                                </button>
                            </form>

                            <form @submit.prevent="complete_cancel(appointment.id,'cancel')">
                                <button type="submit" class="btn btn-danger btn-sm">
                                    Cancel
                                </button>
                            </form>

                        </div>
                    </td>

                </tr>

            </tbody>

            <tbody v-else>
                <tr>
                    <td colspan="6" class="text-center">
                        No upcoming appointment
                    </td>
                </tr>
            </tbody>

        </table>

    </div>

</div>


<div class="card shadow-sm mb-4">

    <div class="card-header bg-primary text-white">
        <h4 class="mb-0">Assigned Patients</h4>
    </div>

    <div class="card-body" style="max-height:350px; overflow-y:auto;">

        <div v-if="assigned_patients && assigned_patients.length">

            <div v-for="patient in assigned_patients"
                :key="patient.id"
                class="card mb-3 shadow-sm">

                <div class="card-body d-flex justify-content-between align-items-center">

                    <h5 class="mb-0">{{ patient.patient_name }}</h5>

                    <router-link :to="{ name:'admin_patient_hist', params:{ id: patient.id } }"
                        class="btn btn-primary btn-sm">
                        View
                    </router-link>

                </div>

            </div>

        </div>

        <div v-else>
            <h5 class="text-center mb-0">No assigned patients</h5>
        </div>

    </div>

</div>


<div class="d-flex justify-content-end">
    <router-link to="/doctor/availability" class="btn btn-secondary btn-sm">
        Provide Availability
    </router-link>
</div>

</div>
    `,
    data:function(){
        return {
            username:"",
            assigned_patients:[],
            upcoming_appointments:[],
            message:""
        }
    },
    mounted(){
        this.loadData()
    },
    methods:{
        loadData(){
            fetch("/api/doctor/get",{
                method:"GET",
                headers:{
                    "Content-type":"application/json",
                    "Authentication-token":localStorage.getItem("auth-token")
                }
            })
            .then(res=>res.json())
            .then((data)=>{
                console.log(data)
                this.username=data.doctor
                this.assigned_patients=data["assigned_patients"]
                this.upcoming_appointments=data["upcoming_appointments"]
            })
        }
        ,
        complete_cancel(id,messages){
            fetch(`/api/doctor/put_status/${id}`,
                {
                    method:"PUT",
                    headers:{
                        "Content-Type":"application/json",
                        "Authentication-token":localStorage.getItem("auth-token")
                    },
                    body:JSON.stringify({message:messages})
                }
            )
            .then(res=>res.json())
            .then((data)=>{
                this.message=data["message"]
                alert(this.message)
                this.loadData()
            })
        }
    }
}