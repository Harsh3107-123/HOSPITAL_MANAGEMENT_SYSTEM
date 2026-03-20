export default {
    template: `
<div class="container-fluid my-4">

    <div class="card shadow-sm mb-4">
        <div class="card-header bg-primary text-white">
            <h4 class="mb-0">Overview</h4>
        </div>

        <div class="card-body">
            <h5 class="fw-bold">{{ name }}</h5>
            <p class="text-muted">{{ description }}</p>
        </div>
    </div>


    <div class="card shadow-sm">
        <div class="card-header bg-primary text-white">
            <h4 class="mb-0">Doctor List</h4>
        </div>

        <div class="card-body">
        <div v-if="doctors && doctors.length">
            <div class="row">

                <div 
                    v-for="doctor in doctors" 
                    :key="doctor.id"
                    class="col-md-4 mb-3"
                >

                    <div class="card h-100 shadow-sm">
                        <div class="card-body text-center">

                            <h5 class="card-title">
                                {{ doctor.name }}
                            </h5>

                            <div class="d-grid gap-2">

                                <router-link
                                    :to="{name:'patient_doctor_availability',params:{id:doctor.id}}"
                                    class="btn btn-success btn-sm"
                                >
                                    Check Availability
                                </router-link>

                                <router-link
                                    :to="{name:'doctor_details',params:{id:doctor.id}}"
                                    class="btn btn-outline-primary btn-sm"
                                >
                                    View Details
                                </router-link>

                            </div>

                        </div>
                    </div>

                </div>

            </div>
            </div>
            <div v-else>
                <h4 class="text-center">No Doctors</h4>
            </div>
        </div>
    </div>

</div>
`,
    data() {
        return {
            doctors: [],
            description: "",
            name: ""
        }
    },

    mounted() {
        this.loadData()
    },

    methods: {
        loadData() {

            const id = this.$route.params.id

            fetch(`/api/patient/department_details/${id}`, {
                method: "GET",
                headers: {
                    "Authentication-token": localStorage.getItem("auth-token")
                }
            })

            .then(res => res.json())

            .then(data => {
                this.description = data.description
                this.name = data.name
                this.doctors = data.doctors
            })

            .catch(err => {
                console.error(err)
            })
        }
    }
}