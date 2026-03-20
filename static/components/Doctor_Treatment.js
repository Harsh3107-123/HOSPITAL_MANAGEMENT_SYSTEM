export default{
template:
`
<div class="container mt-5 d-flex justify-content-center">
    <div class="card shadow p-4" style="width:450px">

        <h4 class="text-center mb-4">Add Doctor</h4>

        <form @submit.prevent="update">

            <div class="mb-3">
                <label class="form-label">Visit Type</label>
                <select class="form-select" v-model="formData.visit_type">
                    <option value="Inperson">Inperson</option>
                    <option value="Online">Online</option>
                </select>
            </div>

            <div class="mb-3">
                <label class="form-label">Test Done</label>
                <input class="form-control"
                       type="text"
                       v-model="formData.test_done"
                       required>
            </div>

            <div class="mb-3">
                <label class="form-label">Diagnosis</label>
                <textarea class="form-control"
                          rows="2"
                          v-model="formData.diagnosis">
                </textarea>
            </div>

            <div class="mb-3">
                <label class="form-label">Prescription</label>
                <textarea class="form-control"
                          rows="2"
                          v-model="formData.prescription">
                </textarea>
            </div>

            <div class="mb-3">
                <label class="form-label">Medicines</label>
                <textarea class="form-control"
                          rows="2"
                          v-model="formData.medicines">
                </textarea>
            </div>

            <div class="d-flex justify-content-between">

                <button type="submit"
                        class="btn btn-primary">
                    Save
                </button>

                <button type="button"
                        class="btn btn-secondary"
                        @click="$router.push('/doctor')">
                    Cancel
                </button>

            </div>

            <p class="text-success text-center mt-3">
                {{message}}
            </p>

        </form>

    </div>
</div>
`,

data(){
    return{
        formData:{
            test_done:"",
            diagnosis:"",
            prescription:"",
            visit_type:"",
            medicines:"",
        },
        message:""
    }
},

methods:{
    update(){

        const id = this.$route.params.id;
        fetch(`/api/put/${id}`,{
            method:"PUT",
            headers:{
                "Content-Type":"application/json",
                "Authentication-token":localStorage.getItem("auth-token")
            },
            body:JSON.stringify(this.formData)
        })
        .then(res=>res.json())
        .then((data)=>{
            this.message=data.message
            this.$router.push("/doctor")
        })

    }
}
}