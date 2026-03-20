export default {
template:`

<div class="container mt-5">

    <div class="text-center mb-5">
        <h1 class="fw-bold">Hospital Management System</h1>
        <p class="text-muted">A simple platform to manage patients, doctors and appointments.</p>
        <img src="/static/images/home.jpeg" class="img-fluid rounded shadow" style="max-width:500px;">
    </div>

    <div class="row text-center">

        <div class="col-md-4 mb-4">
            <div class="card shadow h-100">
                <div class="card-body">
                    <h4 class="card-title">Admin</h4>
                    <p class="card-text">
                        Manage doctors, patients and hospital records.
                    </p>
                </div>
            </div>
        </div>

        <div class="col-md-4 mb-4">
            <div class="card shadow h-100">
                <div class="card-body">
                    <h4 class="card-title">Doctor</h4>
                    <p class="card-text">
                        View appointments and update patient treatments.
                    </p>
                </div>
            </div>
        </div>

        <div class="col-md-4 mb-4">
            <div class="card shadow h-100">
                <div class="card-body">
                    <h4 class="card-title">Patient</h4>
                    <p class="card-text">
                        Book appointments and view medical history.
                    </p>
                </div>
            </div>
        </div>

    </div>

</div>

`
}