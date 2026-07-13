/**
 * theme.js
 * Handles sidebar collapse/expand, dark mode, dropdowns, and alerts.
 * Uses an in-memory flag (not localStorage) purely for the current
 * page load; browser storage is avoided by design for portability.
 */
document.addEventListener("DOMContentLoaded", function () {
    const sidebarToggle = document.getElementById("sidebarToggle");
    const sidebar = document.getElementById("sidebar");

    if (sidebarToggle && sidebar) {
        sidebarToggle.addEventListener("click", function () {
            sidebar.classList.toggle("collapsed");
        });
    }

    const darkModeToggle = document.getElementById("darkModeToggle");
    const htmlEl = document.documentElement;

    if (darkModeToggle) {
        darkModeToggle.addEventListener("click", function () {
            const current = htmlEl.getAttribute("data-bs-theme");
            const next = current === "dark" ? "light" : "dark";
            htmlEl.setAttribute("data-bs-theme", next);

            const icon = darkModeToggle.querySelector("i");
            if (icon) {
                icon.classList.toggle("bi-moon-stars");
                icon.classList.toggle("bi-sun");
            }
        });
    }

    document.querySelectorAll('[data-bs-toggle="dropdown"]').forEach(function (toggle) {
        const dropdown = toggle.closest(".dropdown");
        const menu = dropdown ? dropdown.querySelector(".dropdown-menu") : null;

        if (!dropdown || !menu) {
            return;
        }

        toggle.setAttribute("aria-expanded", "false");
        toggle.addEventListener("click", function (event) {
            event.preventDefault();

            document.querySelectorAll(".dropdown-menu.show").forEach(function (openMenu) {
                if (openMenu !== menu) {
                    openMenu.classList.remove("show");
                    const openToggle = openMenu.closest(".dropdown")?.querySelector('[data-bs-toggle="dropdown"]');
                    if (openToggle) {
                        openToggle.setAttribute("aria-expanded", "false");
                    }
                }
            });

            const isOpen = menu.classList.toggle("show");
            toggle.setAttribute("aria-expanded", String(isOpen));
        });
    });

    document.addEventListener("click", function (event) {
        if (!event.target.closest(".dropdown")) {
            document.querySelectorAll(".dropdown-menu.show").forEach(function (menu) {
                menu.classList.remove("show");
                const toggle = menu.closest(".dropdown")?.querySelector('[data-bs-toggle="dropdown"]');
                if (toggle) {
                    toggle.setAttribute("aria-expanded", "false");
                }
            });
        }

        const alertClose = event.target.closest('[data-bs-dismiss="alert"]');
        if (alertClose) {
            const alert = alertClose.closest(".alert");
            if (alert) {
                alert.remove();
            }
        }
    });
});
