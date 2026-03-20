export default {

    props: ["loggedIn", "role"],

    template: `
<nav class="navbar navbar-expand-lg navbar-dark shadow-sm">
<div class="container">

    <router-link class="navbar-brand fw-bold" style="color:black;" to="/">
        HMS
    </router-link>

    <div class="ms-auto d-flex align-items-center">

        <div v-if="!loggedIn">
            <router-link to="/login" class="btn btn-light me-2">Login</router-link>
            <router-link to="/register" class="btn btn-warning">Register</router-link>
        </div>

        <div v-else-if="role === 'patient'" class="d-flex align-items-center">
        <router-link to="/patient" class="btn btn-light me-2">Dashboard</router-link>
        <router-link to="/patient/edit" class="btn btn-light me-2">Profile Edit</router-link>
            <router-link to="/patient/history" class="btn btn-light me-2">History</router-link>
            <button class="btn btn-danger" @click="logout">Logout</button>
        </div>

        <div v-else-if="role === 'admin'" class="d-flex align-items-center">
        <router-link to="/admin" class="btn btn-light me-2">Dashboard</router-link>
            <button class="btn btn-danger" @click="logout">Logout</button>
        </div>

        <div v-else-if="role === 'doctor'" class="d-flex align-items-center">
        <router-link to="/doctor" class="btn btn-light me-2">Dashboard</router-link>
            <router-link to="/doctor/availability" class="btn btn-light me-2">Availability</router-link>
            <button class="btn btn-danger" @click="logout">Logout</button>
        </div>

    </div>

</div>
</nav>
`,


    methods: {
        logout() {
            localStorage.removeItem("auth-token")  
            localStorage.removeItem("role")
            this.$emit("logout")
            this.$router.push("/")
        }
    }
}