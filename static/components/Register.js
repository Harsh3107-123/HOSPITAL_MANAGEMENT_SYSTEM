export default{
    template:
    `
<div class="d-flex justify-content-center align-item-center mt-5">
    <div class="card shadow p-4" style="width: 350px;">
        <h4 class="text-center mb-3">Register</h4>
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

            <div class="mb-3">
                <label for="Mobile_no">Mobile_no</label>
                <input type="text" id="username" class="form-control" v-model="formData.mobile_no">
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
            .then(response=>response.json())
            .then(data=>{
                this.message=data.message
                alert(this.message)
                this.$router.push('/login').then(()=>window.location.reload())
            })
        }
    }
}