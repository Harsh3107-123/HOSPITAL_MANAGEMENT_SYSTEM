export default{
    template:
    `
<div class="d-flex justify-content-center align-item-center mt-5">
    <div class="card shadow p-4" style="width: 350px;">
        <h4 class="text-center mb-3">Register</h4>
        <p v-if="demo" class="small">Use a fictional @example.com email and a password you only use for this demo.</p>
        <form @submit.prevent="registerUser">
            <div class="mb-3">
                <label for="email" class="form-label">Email</label>
                <input class="form-control" type="email" id="email" v-model="formData.email" placeholder="abc@gmail.com"
                    required>
            </div>

            <div class="mb-3">
                <label for="password" class="form-label">Password</label>
                <input class="form-control" type="password" id="password" v-model="formData.password" required>
            </div>

            <div class="mb-3">
                <label for="username">Username</label>
                <input type="text" id="username" class="form-control" v-model="formData.username">
            </div>

            <div v-if="!demo" class="mb-3">
                <label for="mobile_no">Mobile_no</label>
                <input type="text" id="mobile_no" class="form-control" v-model="formData.mobile_no">
            </div>
            
            <div class="d-grid">
                <button class="btn btn-primary" type="submit">
                    Register
                </button>
            </div>
        </form>
    </div>

</div>
    `
    ,
    data:function(){
        return {
            demo: Boolean(document.querySelector("[data-interactive-demo]")),
            formData:{
                "email":"",
                "password":"",
                "username":"",
                "mobile_no":"",
            },
            "message":""
        }
    },
    methods:{
        registerUser:function(){
            fetch("/api/register_patient",{
                method:"POST",
                headers:{
                    "Content-type":"application/json"
                },
                body:JSON.stringify(this.formData)
            })
            .then(async response => {
                const data = await response.json()
                this.message=data.message
                alert(this.message)
                if (response.ok) this.$router.push('/login')
            })
        }
    }
}