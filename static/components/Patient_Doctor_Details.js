export default {
template:`

<div class="container mt-4">

    <div class="card shadow-sm mx-auto" style="max-width:500px">

        <div class="card-body text-center">

            <img 
            src="https://cdn-icons-png.flaticon.com/512/387/387561.png"
            class="rounded-circle mb-3"
            width="120"
            height="120"
            alt="Doctor Profile"
            />

            <h4 class="fw-bold">{{name}}</h4>

            <p class="text-muted">
                {{department}}
            </p>

            <hr>

            <p>
                {{description}}
            </p>

            <div class="d-grid gap-2">

                <button class="btn btn-success" @click="$router.back()">
                    Back
                </button>

                <router-link
                    :to="{ name:'patient_doctor_availability', params:{ id:$route.params.id } }"
                    class="btn btn-primary"
                >
                    Check availability
                </router-link>

            </div>

        </div>

    </div>

</div>

`,

data(){
    return{
        name:"",
        department:"",
        description:""
    }
},

mounted(){
    this.loadDoctor()
},

methods:{
    loadDoctor(){

        const id=this.$route.params.id

        fetch(`/api/patient/department_details/doctor_details/${id}`,{
            method:"GET",
            headers:{
                "Authentication-token":localStorage.getItem("auth-token")
            }
        })
        .then(res=>res.json())
        .then((data)=>{
            this.name = data.name
            this.department = data["Department/Specialization"]
            this.description = data.description
        })
    }
}
}