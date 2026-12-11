
(function () {
    const NAV = [
        { id: "dashboard", href: "/", label: "Dashboard", icon: "bi-grid-1x2" },
        { id: "farm-input", href: "/farm-input/", label: "Farm Input", icon: "bi-clipboard-check" },
        { id: "crops", href: "/crop-catalog/", label: "Crop Listing", icon: "bi-flower1" },
        { id: "recommendation", href: "/recommendation/", label: "Recommendation", icon: "bi-signpost-split" },
        { id: "admin", href: "/admin/", label: "Admin Panel", icon: "bi-shield-lock" }
    ];

    function escapeHTML(value) {
        return String(value || "").replace(/[&<>"']/g, function (char) {
            return {
                "&": "&amp;",
                "<": "&lt;",
                ">": "&gt;",
                '"': "&quot;",
                "'": "&#039;"
            }[char];
        });
    }

    function addProfileStyles() {
        if (document.getElementById("profile-styles")) return;

        const style = document.createElement("style");
        style.id = "profile-styles";

        style.textContent = `
            #sidebar-root { display:flex; flex-direction:column; min-height:100vh; }
            #sidebar-root .side-nav { flex:1 0 auto; }
            .sidebar-profile { margin:18px 12px 22px; padding:14px; border:1px solid #e5ece5; border-radius:12px; background:#f7faf7; }
            .profile-details { display:flex; align-items:center; gap:11px; min-width:0; }
            .profile-avatar { width:42px; height:42px; flex-shrink:0; display:flex; align-items:center; justify-content:center; border-radius:50%; background:#e3f2e7; color:#238449; font-size:21px; }
            .profile-info { min-width:0; }
            .profile-info strong { display:block; color:#183c27; font-size:13px; font-weight:700; }
            .profile-info small { display:block; color:#718075; font-size:11px; overflow-wrap:anywhere; margin-top:3px; }
            .sidebar-logout { margin:auto 12px 20px; padding-top:15px; border-top:1px solid #e5ece5; }
            .logout-button { width:100%; display:flex; align-items:center; gap:10px; padding:11px; border:0; border-radius:8px; background:transparent; color:#bd4141; font:inherit; font-size:13px; cursor:pointer; text-align:left; }
            .logout-button:hover { background:#fceeee; }
        `;

        document.head.appendChild(style);
    }

    function render() {
        const shell = document.querySelector(".app-shell");

        if (!shell) return;

        const sidebar = document.getElementById("sidebar-root");
        const topbar = document.getElementById("topbar-root");

        if (!sidebar || !topbar) return;

        const csrfForm = document.getElementById("logout-csrf-form");

        const csrfInput = csrfForm
            ? csrfForm.querySelector('input[name="csrfmiddlewaretoken"]')
            : null;

        const csrfToken = csrfInput ? csrfInput.value : "";

        if (!csrfToken) {
            console.error("Logout form CSRF token is missing. Check the page template.");
        }

        const userName = shell.dataset.userName || "Farmer";
        const userEmail = shell.dataset.userEmail || "";

        const page = shell.dataset.page;

        const current = NAV.find(item => item.id === page);

        addProfileStyles();

        sidebar.innerHTML = `
            <a class="brand" href="/">
                <span class="brand-mark" aria-hidden="true">
                    <i class="bi bi-flower1"></i>
                </span>
                <span>
                    <strong>Smart Farm</strong>
                    <small>Profit decision support</small>
                </span>
            </a>

            <div class="sidebar-profile">
                <div class="profile-details">
                    <div class="profile-avatar">
                        <i class="bi bi-person-fill"></i>
                    </div>

                    <div class="profile-info">
                        <strong>${escapeHTML(userName)}</strong>
                        <small>${escapeHTML(userEmail)}</small>
                    </div>
                </div>
            </div>

            <nav class="side-nav" aria-label="Primary">
                ${NAV.map(item => `
                    <a class="side-link${item.id === page ? " active" : ""}"
                       href="${item.href}"
                       ${item.id === page ? 'aria-current="page"' : ""}>
                        <i class="bi ${item.icon}" aria-hidden="true"></i>
                        <span>${item.label}</span>
                    </a>
                `).join("")}
            </nav>

            <form class="sidebar-logout" id="sidebar-logout-form"
                  method="post" action="/logout/">

                <input type="hidden"
                       name="csrfmiddlewaretoken"
                       value="${escapeHTML(csrfToken)}">

                <button class="logout-button" type="submit">
                    <i class="bi bi-box-arrow-right"></i>
                    <span>Logout</span>
                </button>
            </form>
        `;

        topbar.innerHTML = `
            <button class="nav-toggle"
                    type="button"
                    aria-expanded="false"
                    aria-controls="sidebar-root">

                <i class="bi bi-list" aria-hidden="true"></i>
                <span class="visually-hidden">Open navigation</span>
            </button>

            <div class="topbar-title">
                ${current ? current.label : "Smart Farm"}
            </div>

            <div class="topbar-spacer"></div>

            <div class="topbar-meta">
                <time></time>
                <span class="status-pill">Farm Planning Dashboard</span>
            </div>
        `;

        const time = topbar.querySelector("time");
        const today = new Date();

        time.dateTime = today.toISOString().slice(0, 10);

        time.textContent = new Intl.DateTimeFormat("en-IN", {
            day: "numeric",
            month: "short",
            year: "numeric"
        }).format(today);

        const toggle = topbar.querySelector(".nav-toggle");

        const backdrop = document.createElement("button");

        backdrop.className = "nav-backdrop";
        backdrop.type = "button";
        backdrop.setAttribute("aria-label", "Close navigation");

        shell.appendChild(backdrop);

        function setOpen(open) {
            shell.classList.toggle("nav-open", open);

            toggle.setAttribute(
                "aria-expanded",
                open ? "true" : "false"
            );
        }

        toggle.addEventListener("click", function () {
            setOpen(!shell.classList.contains("nav-open"));
        });

        backdrop.addEventListener("click", function () {
            setOpen(false);
        });

        document.addEventListener("keydown", function (event) {
            if (event.key === "Escape") {
                setOpen(false);
            }
        });

        sidebar.addEventListener("click", function (event) {
            if (event.target.closest("a")) {
                setOpen(false);
            }
        });
    }

    document.addEventListener("DOMContentLoaded", render);
})();

