import Home from "./components/Home.js"
import Navbar from "./components/Navbar.js"
import Footer from "./components/Footer.js"
import Doctor from "./components/Doctor.js"
import Admin from "./components/Admin.js"
import Patient from "./components/Patient.js"
import Login from "./components/Login.js"
import Register from "./components/Register.js"
import Admin_Patient_Edit from "./components/Admin_Patient_Edit.js"
import Admin_Patient_Hist from "./components/Admin_Patient_Hist.js"
import Admin_Doctor_Edit from "./components/Admin_Doctor_Edit.js"
import Admin_Add_Doctor from "./components/Admin_Add_Doctor.js"
import Doctor_Treatment from "./components/Doctor_Treatment.js"
import Doctor_Availability from "./components/Doctor_Availability.js"
import Patient_Department from "./components/Patient_Department.js"
import Patient_Doctor_Details from "./components/Patient_Doctor_Details.js"
import Patient_Doctor_Availability from "./components/Patient_Doctor_Availability.js"
import Patient_Profile_History from "./components/Patient_Profile_History.js"
import Patient_Edit from "./components/Patient_Edit.js"

const routes = [
    { path: "/", component: Home },
    { path: "/doctor", component: Doctor },
    { path: "/admin", component: Admin },
    { path: "/patient", component: Patient },
    { path: "/login", component: Login },
    { path: "/register", component: Register },

    { path: "/edit_patient/:id", component: Admin_Patient_Edit, name: "edit_patient" },
    { path: "/admin_patient_hist/:id", component: Admin_Patient_Hist, name: "admin_patient_hist" },
    { path: "/admin/edit_doctor/:id", component: Admin_Doctor_Edit, name: "admin_edit_doctor" },
    { path: "/admin/post_add_doctor", component: Admin_Add_Doctor, name: "admin_add_doctor" },

    { path: "/doctor/update_patient_history/:id", component: Doctor_Treatment, name: "update_history" },
    { path: "/doctor/availability", component: Doctor_Availability },

    { path: "/patient/department/:id", component: Patient_Department, name: "patient_department" },
    { path: "/patient/doctor_details/:id", component: Patient_Doctor_Details, name: "doctor_details" },
    { path: "/patient/doctor_availability/:id", component: Patient_Doctor_Availability, name: "patient_doctor_availability" },
    { path: "/patient/history", component: Patient_Profile_History },
    {path:"/patient/edit",component:Patient_Edit}
]

const router = new VueRouter({ routes })

const app = new Vue({
    el: "#app",
    router,

    data: {
        loggedIn: !!localStorage.getItem("auth-token"),
        role: localStorage.getItem("role")               
    },

    template: `
<div class="d-flex flex-column min-vh-100">

    <nav-bar
        :loggedIn="loggedIn"
        :role="role"
        @logout="handleLogout">
    </nav-bar>

    <main class="flex-fill container py-4">
        <router-view
            :loggedIn="loggedIn"
            @login="handleLogin">
        </router-view>
    </main>

    <hms-footer></hms-footer>

</div>
`,

    components: {
        "nav-bar": Navbar,
        "hms-footer": Footer
    },

    methods: {
        handleLogin(role) {
            this.loggedIn = true
            this.role = role        
        },
        handleLogout() {
            this.loggedIn = false
            this.role = null
        }
    }
})