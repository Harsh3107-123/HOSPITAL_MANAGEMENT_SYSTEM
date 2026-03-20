export default {
    template: `
<div class="d-flex justify-content-center align-items-center mt-5">
  <div class="card shadow p-4" style="width: 350px;">
    <h4 class="text-center mb-3">Login</h4>

    <form @submit.prevent="loginUser">

      <div class="mb-3">
        <label for="email" class="form-label">Email</label>
        <input class="form-control" type="email" id="email" v-model="formData.email" required>
      </div>

      <div class="mb-3">
        <label for="password" class="form-label">Password</label>
        <input class="form-control" type="password" id="password" v-model="formData.password" required>
      </div>

      <div class="d-grid">
        <button class="btn btn-primary" type="submit">Login</button>
      </div>

    </form>

    <p class="text-danger text-center mt-3">{{ message }}</p>

    <div class="mb-3 text-center">
      <p>Not a user? Register here!!</p>
      <router-link to="/register" class="btn btn-warning my-2">Register</router-link>
    </div>

  </div>
</div>
    `,

    data() {
        return {
            formData: { email: "", password: "" },
            message: ""
        }
    },

    methods: {
        loginUser() {
            fetch('/api/login', {
                method: 'POST',
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(this.formData)
            })
            .then(res => res.json())
            .then(data => {
                if (data["auth-token"]) {

                    const role = data.roles[0]

                    localStorage.setItem("auth-token", data["auth-token"])  
                    localStorage.setItem("role", role)

                    this.$emit("login", role)   

                    if (role === "admin") {
                        this.$router.push("/admin")
                    } else if (role === "doctor") {
                        this.$router.push("/doctor")
                    } else {
                        this.$router.push("/patient")
                    }

                } else {
                    this.message = data.message
                }
            })
            .catch(() => {
                this.message = "Server error"
            })
        }
    }
}
  // I am using @submit.prevent instead of @click
  // because forms reload the page by default.
  // .prevent stops that reload and keeps this a SPA.
  // Also this way login works when user presses Enter.