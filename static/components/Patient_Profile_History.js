export default{
    template:
    `
<div>
    <div class="card shadow-sm">
        <div class="card-header bg-dark text-white">
            <h4 class="mb-0">My medical  History</h4>
        </div>
        <div class="text-end my-2">
           <button @click="export_as_csv" class="btn btn-success">Export As Csv</button>
        </div>
        <div class="card-body">
            <table class="table table-hover table-bordered align-middle text-center">
                <thead class="table-light">
                    <tr>
                        <th>ID</th>
                        <th>Date</th>
                        <th>Doctor Name</th>
                        <th>Visit Type</th>
                        <th>Test Done</th>
                        <th>Diagnosis </th>
                        <th>Prescription</th>
                        <th>Notes</th>
                    </tr>
                </thead> 
                <tbody v-if="history && history.length">
                    <tr v-for="hist in history" :key="hist.id">

                        <td>{{ hist.id }}</td>
                        <td>{{hist.date}}</td>
                        <td>{{hist.doctor_name}}</td>
                        <td>{{ hist.visit_type }}</td>
                        <td>{{ hist.test_done }}</td>
                        <td>{{ hist.diagnosis }}</td>
                        <td>{{ hist.prescription }}</td>
                        <td>{{ hist.medicine_and_doctor_notes }}</td>
                    </tr>
                </tbody>
                <tbody v-else>
                <tr>
                <td colspan="8" class="text-center">
                No patient history
                </td>
                </tr>
                </tbody>
            </table>
        </div>

    </div>
</div>
    `,
    data:function(){
        return {
            patient:"",
            department:"",
            history:[],
            message:""
        }
    },
    mounted(){
        this.loaddata()
    },
    methods:{
        loaddata(){
    
            fetch(`/api/patient/dashboard/history`,
                {
                    method:"GET",
                    headers:{
                        "Content-type":"application/json",
                        "Authentication-token":localStorage.getItem("auth-token")
                    }
                }
            )
            .then(res=>res.json())
            .then((data)=>{this.history=data["history"]
                this.patient=data["patient"]
            })
        },
        export_as_csv(){
            fetch("/api/patient/export",
                {
                    headers:{
                        "Content-type":"application/json",
                        "Authentication-token":localStorage.getItem("auth-token")
                    }
                }
            )
            .then(async response => {
                if (!response.ok) {
                    const data = await response.json()
                    alert(data.message || "Unable to export appointments.")
                    return
                }
                const url = URL.createObjectURL(await response.blob())
                const link = document.createElement("a")
                link.href = url
                link.download = "appointment-history.csv"
                link.click()
                setTimeout(() => URL.revokeObjectURL(url), 1000)
            })
        }
    }

}