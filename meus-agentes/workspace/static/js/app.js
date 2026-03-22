/* Monolith — minimal client-side JS (HTMX does the heavy lifting) */

document.addEventListener("DOMContentLoaded", () => {
    initSidebar();
    initToasts();
});

/* ── Sidebar collapse ─────────────────────────────────────── */

function initSidebar() {
    const toggle = document.getElementById("sidebar-toggle");
    const sidebar = document.getElementById("sidebar");
    const main = document.getElementById("main-container");
    if (!toggle || !sidebar) return;

    toggle.addEventListener("click", () => {
        sidebar.classList.toggle("w-64");
        sidebar.classList.toggle("w-14");
        sidebar.classList.toggle("sidebar-collapsed");
        if (main) {
            main.classList.toggle("ml-64");
            main.classList.toggle("ml-14");
        }
        const labels = sidebar.querySelectorAll(".sidebar-label");
        labels.forEach((el) => el.classList.toggle("hidden"));
    });
}

/* ── Toast system ─────────────────────────────────────────── */

function initToasts() {
    document.body.addEventListener("htmx:afterSwap", (e) => {
        const toast = e.detail.target.querySelector(".toast-enter");
        if (!toast) return;
        setTimeout(() => {
            toast.classList.remove("toast-enter");
            toast.classList.add("toast-exit");
            setTimeout(() => toast.remove(), 300);
        }, 3000);
    });
}

function showToast(message, type = "info") {
    const container =
        document.getElementById("toast-container") || createToastContainer();
    const colors = {
        info: "border-primary bg-surface-container-high text-on-surface",
        success: "border-tertiary-fixed bg-surface-container-high text-tertiary-fixed",
        error: "border-error bg-surface-container-high text-error",
    };
    const toast = document.createElement("div");
    toast.className = `toast-enter px-4 py-3 rounded-lg border text-sm font-body mb-2 ${colors[type] || colors.info}`;
    toast.textContent = message;
    container.appendChild(toast);
    setTimeout(() => {
        toast.classList.remove("toast-enter");
        toast.classList.add("toast-exit");
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

function createToastContainer() {
    const c = document.createElement("div");
    c.id = "toast-container";
    c.className = "fixed top-20 right-6 z-[100] flex flex-col gap-2 w-80";
    document.body.appendChild(c);
    return c;
}
