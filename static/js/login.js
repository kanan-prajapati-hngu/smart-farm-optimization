
(function () {
    document.addEventListener("DOMContentLoaded", function () {

        const passwordInput = document.getElementById("id_password");
        const togglePassword = document.getElementById("toggle-password");
        const passwordIcon = document.getElementById("password-icon");

        if (!passwordInput || !togglePassword || !passwordIcon) {
            return;
        }

        togglePassword.addEventListener("click", function () {

            const show = passwordInput.type === "password";

            passwordInput.type = show ? "text" : "password";

            passwordIcon.className = show
                ? "bi bi-eye-slash"
                : "bi bi-eye";

            togglePassword.setAttribute(
                "aria-label",
                show ? "Hide password" : "Show password"
            );

        });

    });
})();
