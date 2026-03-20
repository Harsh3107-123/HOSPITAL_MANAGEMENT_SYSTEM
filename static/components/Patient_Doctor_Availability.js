export default {

template:`
<div class="container mt-4">

    <div class="card shadow">

        <div class="card-header bg-primary text-white">
            <h4 class="text-center mb-0">Doctor Available Slots</h4>
        </div>

        <div class="card-body">

            <div v-for="(daySlots,date) in groupedSlots" :key="date" class="mb-4">

                <h5 class="text-primary">{{date}}</h5>

                <table class="table table-bordered text-center">

                    <thead class="table-light">
                        <tr>
                            <th>Time Slot</th>
                            <th>Action</th>
                        </tr>
                    </thead>

                    <tbody>

                        <tr v-for="slot in daySlots" :key="slot.starttime">

                            <td>
                                {{slot.starttime}} - {{slot.endtime}}
                            </td>

                            <td>

                                <button
                                    class="btn btn-success btn-sm"
                                    :disabled="slot.isbooked=='True'"
                                    @click="bookSlot(slot)"
                                >
                                    Book
                                </button>

                            </td>

                        </tr>

                    </tbody>

                </table>

            </div>

        </div>

    </div>

</div>
`,

data(){
    return{
        slots:[]
    }
},

mounted(){
    this.loadSlots()
},

computed:{

groupedSlots(){

    let grouped={}

    this.slots.forEach(slot=>{

        if(!grouped[slot.date]){
            grouped[slot.date]=[]
        }

        grouped[slot.date].push(slot)

    })

    return grouped
}

},

methods:{

loadSlots(){

    const id=this.$route.params.id

    fetch(`/api/patient/department_details/${id}/doctor_availability`,{
        headers:{
            "Authentication-token":localStorage.getItem("auth-token")
        }
    })
    .then(res=>res.json())
    .then(data=>{
        this.slots=data
    })

},

bookSlot(slot){

    const id=this.$route.params.id

    fetch(`/api/patient/department_details/${id}/doctor_availability`,{
        method:"POST",
        headers:{
            "Content-Type":"application/json",
            "Authentication-token":localStorage.getItem("auth-token")
        },
        body:JSON.stringify({
            date:slot.date,
            start_time:slot.starttime
        })
    })
    .then(res=>res.json())
    .then(data=>{
        alert(data.message)
        this.loadSlots()
        this.$router.go("/patient")
    })

}

}

}