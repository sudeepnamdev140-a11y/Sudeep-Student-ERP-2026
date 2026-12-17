document.addEventListener("DOMContentLoaded", function () {

    console.log("ERP JavaScript loaded successfully.");


    // ==========================================
    // AUTO HIDE FLASH MESSAGES
    // ==========================================

    const alerts = document.querySelectorAll(".alert");

    alerts.forEach(function (alert) {

        setTimeout(function () {

            alert.style.transition = "opacity 0.5s ease";
            alert.style.opacity = "0";

            setTimeout(function () {
                alert.remove();
            }, 500);

        }, 4000);

    });


    // ==========================================
    // DELETE CONFIRMATION
    // ==========================================

    const deleteButtons = document.querySelectorAll(
        ".delete-btn, [data-confirm-delete]"
    );

    deleteButtons.forEach(function (button) {

        button.addEventListener("click", function (event) {

            const confirmed = confirm(
                "Are you sure you want to delete this record?"
            );

            if (!confirmed) {
                event.preventDefault();
            }

        });

    });


    // ==========================================
    // FORM SUBMIT BUTTON
    // ==========================================

    const forms = document.querySelectorAll("form");

    forms.forEach(function (form) {

        form.addEventListener("submit", function () {

            const submitButtons = form.querySelectorAll(
                'button[type="submit"], input[type="submit"]'
            );

            submitButtons.forEach(function (button) {

                button.disabled = true;

                if (button.tagName === "BUTTON") {
                    button.innerText = "Processing...";
                }

            });

        });

    });


    // ==========================================
    // PHONE NUMBER INPUT
    // ==========================================

    const phoneInputs = document.querySelectorAll(
        'input[name="phone"]'
    );

    phoneInputs.forEach(function (input) {

        input.addEventListener("input", function () {

            this.value = this.value.replace(
                /[^0-9+]/g,
                ""
            );

        });

    });


    // ==========================================
    // REMOVE EXTRA SPACES
    // ==========================================

    const textInputs = document.querySelectorAll(
        'input[type="text"], input[type="email"]'
    );

    textInputs.forEach(function (input) {

        input.addEventListener("blur", function () {

            this.value = this.value.trim();

        });

    });


    // ==========================================
    // DASHBOARD LINK LOG
    // ==========================================

    const dashboardLinks = document.querySelectorAll(
        ".dashboard-card a"
    );

    dashboardLinks.forEach(function (link) {

        link.addEventListener("click", function () {

            console.log(
                "Dashboard link clicked:",
                this.href
            );

        });

    });


    // ==========================================
    // DEPARTMENT → COURSE FILTER
    // ==========================================

    const departmentSelect = document.querySelector(
        'select[name="department_id"]'
    );

    const courseSelect = document.querySelector(
        'select[name="course_id"]'
    );


    if (departmentSelect && courseSelect) {

        const courseOptions = Array.from(
            courseSelect.options
        );


        function filterCourses() {

            const selectedDepartment =
                departmentSelect.value;


            courseSelect.innerHTML = "";


            const defaultOption =
                document.createElement("option");

            defaultOption.value = "";
            defaultOption.textContent =
                selectedDepartment
                    ? "Select Course"
                    : "Select Department First";

            courseSelect.appendChild(
                defaultOption
            );


            if (!selectedDepartment) {

                courseSelect.disabled = true;

                return;
            }


            courseSelect.disabled = false;


            courseOptions.forEach(function (option) {

                if (!option.dataset.department) {
                    return;
                }


                if (
                    option.dataset.department ===
                    selectedDepartment
                ) {

                    courseSelect.appendChild(
                        option.cloneNode(true)
                    );

                }

            });

        }


        departmentSelect.addEventListener(
            "change",
            function () {

                filterCourses();

            }
        );


        // Run once when page loads
        filterCourses();

    }

});