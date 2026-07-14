function setupThemeToggle() {
    const button = document.getElementById("themeToggle");
    if (!button) return;

    const icon = button.querySelector("i");
    const updateIcon = () => {
        const isLightMode = document.body.classList.contains("light-mode");
        icon.className = isLightMode ? "fa-solid fa-moon" : "fa-solid fa-sun";
        button.setAttribute("aria-label", isLightMode ? "Switch to dark mode" : "Switch to bright mode");
    };

    updateIcon();
    button.addEventListener("click", () => {
        document.body.classList.toggle("light-mode");
        updateIcon();
    });
}

function setupCandidateLoginLink() {
    document.querySelectorAll(".profile-chip").forEach((button) => {
        button.removeAttribute("data-bs-toggle");
        button.addEventListener("click", (event) => {
            event.preventDefault();
            window.location.href = "/login";
        });
    });
}

function setupTableSearch() {
    const input = document.getElementById("candidateSearch");
    const table = document.getElementById("candidateTable");
    if (!input || !table) return;

    input.addEventListener("input", () => {
        const query = input.value.toLowerCase();
        table.querySelectorAll("tbody tr").forEach((row) => {
            row.style.display = row.textContent.toLowerCase().includes(query) ? "" : "none";
        });
    });
}

function colorScores() {
    document.querySelectorAll(".score-badge").forEach((badge) => {
        const score = Number.parseFloat(badge.dataset.score || "0");
        let color = "#ef4444";
        if (score >= 90) color = "#22c55e";
        else if (score >= 75) color = "#3b82f6";
        else if (score >= 60) color = "#f59e0b";
        badge.style.color = color;
        badge.style.border = `1px solid ${color}`;
        badge.style.background = `${color}22`;
    });
}

document.addEventListener("DOMContentLoaded", () => {
    setupThemeToggle();
    setupCandidateLoginLink();
    setupTableSearch();
    colorScores();
});
