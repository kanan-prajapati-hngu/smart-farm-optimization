
const loginForm = document.getElementById("login-form");

const emailInput = document.getElementById("email");
const passwordInput = document.getElementById("password");

const togglePassword = document.getElementById("toggle-password");
const passwordIcon = document.getElementById("password-icon");

const loginMessage = document.getElementById("login-message");

// Email validation
emailInput.addEventListener("input", function () {
    this.classList.remove("is-invalid");
});

// Password validation
passwordInput.addEventListener("input", function () {
    this.classList.remove("is-invalid");
});

// Show / Hide Password
togglePassword.addEventListener("click", function () {
    if (passwordInput.type === "password") {
        passwordInput.type = "text";
        passwordIcon.className = "bi bi-eye-slash";
        this.setAttribute("aria-label", "Hide password");
    } else {
        passwordInput.type = "password";
        passwordIcon.className = "bi bi-eye";
        this.setAttribute("aria-label", "Show password");
    }
});

// Login form validation
loginForm.addEventListener("submit", function (event) {
    event.preventDefault();

    let isValid = true;

    loginMessage.textContent = "";
    loginMessage.className = "small mt-3";

    // Email validation
    if (!emailInput.validity.valid || emailInput.value.trim() === "") {
        emailInput.classList.add("is-invalid");
        isValid = false;
    } else {
        emailInput.classList.remove("is-invalid");
    }

    // Password validation
    if (passwordInput.value.trim() === "") {
        passwordInput.classList.add("is-invalid");
        isValid = false;
    } else {
        passwordInput.classList.remove("is-invalid");
    }

    if (!isValid) {
        loginMessage.textContent = "Please enter valid login details.";
        loginMessage.classList.add("text-danger");
        return;
    }

    // Save demo login session
    sessionStorage.setItem(
        "smartfarm_user_email",
        emailInput.value.trim()
    );

    loginMessage.textContent = "Login successful! Redirecting to Dashboard...";
    loginMessage.classList.add("text-success");

    setTimeout(function () {
        window.location.href = "/";
    }, 1000);
});
