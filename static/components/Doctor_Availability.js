export default {

template: `
<div class="container mt-4">

    <div class="card shadow">

        <div class="card-header bg-primary text-white">
            <h4 class="text-center mb-0">Provide Availability</h4>
        </div>

        <div class="card-body">

            <form @submit.prevent="saveAvailability">

                <div v-for="day in availability" :key="day.date" class="mb-4">

                    <h5 class="mb-3">{{ day.date }}</h5>

                    <table class="table table-bordered text-center">

                        <thead class="table-light">
                            <tr>
                                <th>Time Slot</th>
                                <th>Available</th>
                            </tr>
                        </thead>

                        <tbody>

                            <tr v-for="slot in day.slots" :key="slot.id">

                                <td>
                                    {{ slot.start }} - {{ slot.end }}
                                </td>

                                <td>
                                    <input
                                        type="checkbox"
                                        v-model="slot.available"
                                        :disabled="slot.booked"
                                    >
                                </td>

                            </tr>

                        </tbody>

                    </table>

                </div>

                <div class="text-center">
                    <button class="btn btn-success px-4">
                        Save Availability
                    </button>
                </div>

            </form>

        </div>

    </div>

</div>
`,

data() {
    return {
        availability: []
    }
},

mounted() {
    this.loadSlots()
},

methods: {

    loadSlots() {

        fetch("/api/doctor/availability", {
            headers: {
                "Authentication-token": localStorage.getItem("auth-token")
            }
        })
        .then(res => res.json())
        .then(data => {

            let grouped = {}

            data.forEach(slot => {

                if (!grouped[slot.date]) {
                    grouped[slot.date] = {
                        date: slot.date,
                        slots: []
                    }
                }

                grouped[slot.date].slots.push(slot)

            })

            this.availability = Object.values(grouped)

        })

    },

    saveAvailability() {

        let payload = []

        this.availability.forEach(day => {

            day.slots.forEach(slot => {

                payload.push({
                    id: slot.id,
                    available: slot.available
                })

            })

        })

        fetch("/api/doctor/post_availability", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "Authentication-token": localStorage.getItem("auth-token")
            },
            body: JSON.stringify(payload)
        })
        .then(res => res.json())
        .then(data => {
            alert(data.message)
            this.$router.push("/doctor")
        })

    }

}

}