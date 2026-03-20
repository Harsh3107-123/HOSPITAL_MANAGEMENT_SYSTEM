export default{
template:
`
<div class="container mt-5 d-flex justify-content-center">
    <div class="card shadow p-4" style="width:450px">

        <h4 class="text-center mb-4">Edit Doctor</h4>

        <form @submit.prevent="editUser">

            <div class="mb-3">
                <label class="form-label">Email</label>
                <input class="form-control"
                       type="email"
                       v-model="formData.email"
                       placeholder="abc@gmail.com"
                       required>
            </div>

            <div class="mb-3">
                <label class="form-label">Password</label>
                <input class="form-control"
                       type="password"
                       v-model="formData.password"
                       placeholder="Enter new password (optional)">
            </div>

            <div class="mb-3">
                <label class="form-label">Username</label>
                <input type="text"
                       class="form-control"
                       v-model="formData.username">
            </div>

            <div class="mb-3">
                <label class="form-label">Mobile No</label>
                <input type="text"
                       class="form-control"
                       v-model="formData.mobile_no">
            </div>

            <div class="mb-3">
                <label class="form-label">Description</label>
                <textarea class="form-control"
                          rows="2"
                          v-model="formData.description">
                </textarea>
            </div>

            <div class="mb-4">
                <label class="form-label">Department</label>

                <select class="form-select"
                        v-model="formData.department">

                    <option disabled value="">Select Department</option>

                    <option v-for="department in departments"
                            :key="department"
                            :value="department">
                        {{department}}
                    </option>

                </select>
            </div>

            <div class="d-flex justify-content-between">

                <button class="btn btn-success">
                    Update
                </button>

                <button type="button"
                        class="btn btn-secondary"
                        @click="$router.push('/admin')">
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

    mounted(){
        this.loaddata()
    },

    data(){
        return{
            formData:{
                email:"",
                password:"",
                username:"",
                mobile_no:"",
                description:"",
                department:""
            },
            departments:[],
            message:""
        }
    },

    methods:{

        loaddata(){
            const id = this.$route.params.id

            fetch(`/api/admin_edit_doctor/get/${id}`,{
                method:"GET",
                headers:{
                    "Content-Type":"application/json",
                    "Authentication-token":localStorage.getItem("auth-token")
                }
            })
            .then(res=>res.json())
            .then((data)=>{
                console.log(data)
                this.formData.email = data.user_details["email"]
                this.formData.username = data.user_details["username"]
                this.formData.mobile_no = data.user_details["mobile_no"]
                this.formData.description = data.user_details["description"]
                this.formData.department=data.user_details["department"]
                // this.formData.password=data["password"]
                this.departments=data["department"]
            })
        },

        editUser(){
            const id = this.$route.params.id

            fetch(`/api/admin/put_edit_doctor/${id}`,{
                method:"PUT",
                headers:{
                    "Content-Type":"application/json",
                    "Authentication-token":localStorage.getItem("auth-token")
                },
                body:JSON.stringify(this.formData)
            })
            .then(res=>res.json())
            .then((data)=>{
                this.message=data["message"]
                console.log(data)
                alert(this.message)
                this.$router.push("/admin")
            })
        
        }
    }
}