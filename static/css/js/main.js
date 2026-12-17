// ==========================================
// ERP Student Management System
// Main JavaScript File
// ==========================================

document.addEventListener("DOMContentLoaded", function () {

    console.log("ERP JavaScript loaded successfully.");

    // ------------------------------------------
    // Auto-hide flash messages
    // ------------------------------------------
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


    // ------------------------------------------
    // Confirm delete actions
    // ------------------------------------------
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


    // ------------------------------------------
    // Prevent double form submission
    // ------------------------------------------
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


    // ------------------------------------------
    // Simple phone number validation
    // ------------------------------------------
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


    // ------------------------------------------
    // Automatically hide empty spaces
    // ------------------------------------------
    const textInputs = document.querySelectorAll(
        'input[type="text"], input[type="email"]'
    );

    textInputs.forEach(function (input) {

        input.addEventListener("blur", function () {
            this.value = this.value.trim();
        });

    });


    // ------------------------------------------
    // Dashboard link checking
    // ------------------------------------------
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

});