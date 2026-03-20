export default{
    template:
    `
<div class="d-flex justify-content-center align-items-center mt-5">
    <div class="card shadow p-4" style="width: 350px;">
        <h4 class="text-center mb-3">Edit Patient</h4>

        <form @submit.prevent="editUser">

            <div class="mb-3">
                <label for="email" class="form-label">Email</label>
                <input class="form-control" type="email" id="email"
                v-model="formData.email"
                placeholder="abc@gmail.com" required>
            </div>

            <div class="mb-3">
                <label for="password" class="form-label">Password</label>
                <input class="form-control"
                    type="password"
                    id="password"
                    v-model="formData.password"
                    placeholder="Enter new password (optional)">
            </div>

            <div class="mb-3">
                <label for="username">Username</label>
                <input type="text"
                id="username"
                class="form-control"
                v-model="formData.username">
            </div>

            <div class="mb-3">
                <label for="mobile_no">Mobile_no</label>
                <input type="text"
                id="mobile_no"
                class="form-control"
                v-model="formData.mobile_no">
            </div>

            <div class="mb-3">
                <label for="description">Description</label>
                <input type="text"
                id="description"
                class="form-control"
                v-model="formData.description">
            </div>

            <div class="d-grid">
                <button class="btn btn-primary" type="submit">
                    Update
                </button>
            </div>

            <p class="text-success text-center mt-2">{{message}}</p>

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
            },
            message:""
        }
    },

    methods:{

        loaddata(){
            const id = this.$route.params.id

            fetch(`/api/admin_edit_patient/get/${id}`,{
                method:"GET",
                headers:{
                    "Content-Type":"application/json",
                    "Authentication-token":localStorage.getItem("auth-token")
                }
            })
            .then(res=>res.json())
            .then((data)=>{
                console.log(data)
                this.formData.email = data["email"]
                this.formData.username = data["username"]
                this.formData.mobile_no = data["mobile_no"]
                this.formData.description = data["description"]
                // this.formData.password=data["password"]
            })
        },

        editUser(){
            const id = this.$route.params.id

            fetch(`/api/admin/put_edit_patient/${id}`,{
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