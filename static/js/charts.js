/**
 * charts.js
 * ---------
 * Renders Chart.js visualizations for the dashboard (income vs expense
 * trend, category distribution) and the analytics page (category-wise
 * spending bar chart). Reads data injected by the server via
 * window.dashboardData / window.analyticsData.
 */

(function () {
    const isDark = document.documentElement.getAttribute("data-theme") === "dark";
    const gridColor = isDark ? "rgba(255,255,255,0.08)" : "rgba(0,0,0,0.06)";
    const textColor = isDark ? "#cbd5e1" : "#4b5563";

    Chart.defaults.font.family = "Poppins, sans-serif";
    Chart.defaults.color = textColor;

    const palette = ["#6366f1", "#8b5cf6", "#ec4899", "#f59e0b", "#10b981", "#3b82f6", "#ef4444", "#14b8a6", "#a855f7", "#f97316"];

    // ---- Dashboard: Income vs Expense trend (line chart) --------------------
    if (window.dashboardData) {
        const trendCtx = document.getElementById("trendChart");
        if (trendCtx) {
            new Chart(trendCtx, {
                type: "line",
                data: {
                    labels: window.dashboardData.trendLabels,
                    datasets: [
                        {
                            label: "Income",
                            data: window.dashboardData.trendIncome,
                            borderColor: "#10b981",
                            backgroundColor: "rgba(16,185,129,0.15)",
                            tension: 0.4,
                            fill: true,
                            pointRadius: 3,
                        },
                        {
                            label: "Expense",
                            data: window.dashboardData.trendExpense,
                            borderColor: "#ef4444",
                            backgroundColor: "rgba(239,68,68,0.12)",
                            tension: 0.4,
                            fill: true,
                            pointRadius: 3,
                        },
                    ],
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { position: "top" } },
                    scales: {
                        x: { grid: { color: gridColor } },
                        y: { grid: { color: gridColor }, beginAtZero: true },
                    },
                },
            });
        }

        // ---- Dashboard: Category distribution (doughnut) ------------------------
        const categoryCtx = document.getElementById("categoryChart");
        if (categoryCtx && window.dashboardData.categoryLabels.length) {
            new Chart(categoryCtx, {
                type: "doughnut",
                data: {
                    labels: window.dashboardData.categoryLabels,
                    datasets: [
                        {
                            data: window.dashboardData.categoryValues,
                            backgroundColor: palette,
                            borderWidth: 2,
                            borderColor: isDark ? "#1e2037" : "#ffffff",
                        },
                    ],
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { position: "bottom", labels: { boxWidth: 12, font: { size: 11 } } } },
                },
            });
        }
    }

    // ---- Analytics: Category-wise spending (bar chart) -------------------------
    if (window.analyticsData && window.analyticsData.labels && window.analyticsData.labels.length) {
        const analyticsCtx = document.getElementById("analyticsCategoryChart");
        if (analyticsCtx) {
            new Chart(analyticsCtx, {
                type: "bar",
                data: {
                    labels: window.analyticsData.labels,
                    datasets: [
                        {
                            label: "Amount Spent",
                            data: window.analyticsData.values,
                            backgroundColor: palette,
                            borderRadius: 8,
                        },
                    ],
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { display: false } },
                    scales: {
                        x: { grid: { display: false } },
                        y: { grid: { color: gridColor }, beginAtZero: true },
                    },
                },
            });
        }
    }
})();
