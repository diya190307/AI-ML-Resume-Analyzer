
document.addEventListener("DOMContentLoaded", function () {

    console.log("AI Resume Analyzer loaded successfully.");

    // =====================================
    // 1. THEME TOGGLE
    // =====================================

    const themeToggle = document.getElementById("themeToggle");
    const themeIcon = document.getElementById("themeIcon");
    const html = document.documentElement;

    let savedTheme = localStorage.getItem("theme") || "light";

    function applyTheme(theme) {

        html.setAttribute("data-theme", theme);
        localStorage.setItem("theme", theme);

        if (themeIcon && themeToggle) {

            if (theme === "dark") {

                themeIcon.textContent = "☀️";
                themeToggle.setAttribute("aria-label", "Switch to light theme");
                themeToggle.setAttribute("title", "Switch to light theme");

            } else {

                themeIcon.textContent = "🌙";
                themeToggle.setAttribute("aria-label", "Switch to dark theme");
                themeToggle.setAttribute("title", "Switch to dark theme");

            }
        }
    }

    // Set initial theme
    applyTheme(savedTheme);

    // Toggle theme
    if (themeToggle) {

        themeToggle.addEventListener("click", function () {

            const currentTheme = html.getAttribute("data-theme");

            const newTheme =
                currentTheme === "dark" ? "light" : "dark";

            applyTheme(newTheme);

        });
    }


    // =====================================
    // 2. SKILL DISTRIBUTION CHART
    // =====================================

    const distributionElement =
        document.getElementById("distribution-data");

    const distributionCanvas =
        document.getElementById("distributionChart");

    if (distributionElement && distributionCanvas && typeof Chart !== "undefined") {

        const distributionData = JSON.parse(
            distributionElement.textContent
        );

        new Chart(distributionCanvas, {

            type: "pie",

            data: {
                labels: Object.keys(distributionData),

                datasets: [{
                    data: Object.values(distributionData),

                    backgroundColor: [
                        "#7047B8",
                        "#D946A6",
                        "#A78BFA",
                        "#EC8BCB",
                        "#8B5CF6"
                    ],

                    borderWidth: 0
                }]
            },

            options: {
                responsive: true,
                maintainAspectRatio: false,

                plugins: {
                    legend: {
                        position: "bottom"
                    }
                }
            }
        });
    }

});
