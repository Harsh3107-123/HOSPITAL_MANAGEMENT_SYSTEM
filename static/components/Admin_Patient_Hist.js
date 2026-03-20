export default{
    template:
    `
<div>
    <div class="card shadow-sm">
        <div class="card-header bg-dark text-white">
            <h4 class="mb-0">{{this.patient}} medical  History</h4>
        </div>
        <div class="card-body">
            <table class="table table-hover table-bordered align-middle text-center">
                <thead class="table-light">
                    <tr>
                        <th>ID</th>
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
                        <td>{{ hist.visit_type }}</td>
                        <td>{{ hist.test_done }}</td>
                        <td>{{ hist.diagnosis }}</td>
                        <td>{{ hist.prescription }}</td>
                        <td>{{ hist.notes }}</td>
                    </tr>
                </tbody>
                <tbody v-else>
                <tr>
                <td colspan="6" class="text-center">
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
            const id=this.$route.params.id
            fetch(`/api/admin/get_patient_hist/${id}`,
                {
                    method:"GET",
                    headers:{
                        "Content-type":"application/json",
                        "Authentication-token":localStorage.getItem("auth-token")
                    }
                }
            )
            .then(res=>res.json())
            .then((data)=>{
                this.history=data["all_hist"]
                this.patient=data["patient"]
            })
        }
    }

}