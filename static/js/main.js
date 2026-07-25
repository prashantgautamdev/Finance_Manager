/**
 * main.js
 * -------
 * Handles sidebar toggling (mobile), dark-mode toggling with server-side
 * persistence, and small UX niceties like auto-dismissing flash messages.
 */

document.addEventListener("DOMContentLoaded", () => {
    // ---- Sidebar toggle (mobile) ---------------------------------------
    const sidebar = document.getElementById("sidebar");
    const sidebarToggle = document.getElementById("sidebarToggle");

    if (sidebarToggle && sidebar) {
        sidebarToggle.addEventListener("click", () => {
            sidebar.classList.toggle("show");
        });

        document.addEventListener("click", (event) => {
            const isClickInsideSidebar = sidebar.contains(event.target);
            const isClickOnToggle = sidebarToggle.contains(event.target);
            if (!isClickInsideSidebar && !isClickOnToggle && window.innerWidth < 992) {
                sidebar.classList.remove("show");
            }
        });
    }

    // ---- Dark mode toggle -----------------------------------------------
    const themeToggle = document.getElementById("themeToggle");
    const themeIcon = document.getElementById("themeIcon");
    const htmlEl = document.documentElement;

    function updateThemeIcon() {
        const theme = htmlEl.getAttribute("data-theme");
        if (themeIcon) {
            themeIcon.className = theme === "dark" ? "bi bi-sun-fill" : "bi bi-moon-stars-fill";
        }
    }
    updateThemeIcon();

    if (themeToggle) {
        themeToggle.addEventListener("click", async () => {
            const current = htmlEl.getAttribute("data-theme");
            const next = current === "dark" ? "light" : "dark";
            htmlEl.setAttribute("data-theme", next);
            updateThemeIcon();

            try {
                await fetch("/settings/theme-toggle", { method: "POST" });
            } catch (err) {
                console.error("Could not persist theme preference:", err);
            }
        });
    }

    // ---- Auto-dismiss flash messages after 6 seconds ---------------------
    document.querySelectorAll(".flash-stack .alert").forEach((alertEl) => {
        setTimeout(() => {
            const bsAlert = bootstrap.Alert.getOrCreateInstance(alertEl);
            if (bsAlert) bsAlert.close();
        }, 6000);
    });
});
