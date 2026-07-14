const chartColors = {
    primary: "#3b82f6",
    success: "#22c55e",
    warning: "#f59e0b",
    danger: "#ef4444",
    text: "#f8fafc",
    grid: "rgba(203,213,225,0.14)"
};

function baseOptions(title) {
    return {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: { labels: { color: chartColors.text } },
            title: { display: true, text: title, color: chartColors.text, font: { size: 16, weight: "bold" } }
        },
        scales: {
            x: { ticks: { color: chartColors.text }, grid: { color: chartColors.grid } },
            y: { ticks: { color: chartColors.text }, grid: { color: chartColors.grid } }
        },
        animation: { duration: 900, easing: "easeOutQuart" }
    };
}

async function fetchChartData() {
    const response = await fetch("/api/chart-data");
    if (!response.ok) throw new Error("Unable to load chart data");
    return response.json();
}

function histogram(values, bucketSize = 10) {
    const buckets = {};
    values.forEach((value) => {
        const bucket = Math.floor(Number(value) / bucketSize) * bucketSize;
        const label = `${bucket}-${bucket + bucketSize}`;
        buckets[label] = (buckets[label] || 0) + 1;
    });
    return {
        labels: Object.keys(buckets),
        values: Object.values(buckets)
    };
}

async function loadDashboardCharts() {
    const data = await fetchChartData();
    const ranking = data.ranking || [];
    const scoreValues = (data.scores || []).map((item) => item.final_score);

    const rankingCanvas = document.getElementById("rankingChart");
    if (rankingCanvas) {
        new Chart(rankingCanvas, {
            type: "bar",
            data: {
                labels: ranking.map((row) => row.candidate),
                datasets: [{ label: "Final Score", data: ranking.map((row) => row.final_score), backgroundColor: chartColors.primary }]
            },
            options: baseOptions("Candidate Ranking")
        });
    }

    const distribution = histogram(scoreValues);
    const scoreCanvas = document.getElementById("scoreDistributionChart");
    if (scoreCanvas) {
        new Chart(scoreCanvas, {
            type: "bar",
            data: {
                labels: distribution.labels,
                datasets: [{ label: "Candidates", data: distribution.values, backgroundColor: chartColors.success }]
            },
            options: baseOptions("Score Distribution")
        });
    }

    const comparisonCanvas = document.getElementById("comparisonChart");
    if (comparisonCanvas) {
        new Chart(comparisonCanvas, {
            type: "bar",
            data: {
                labels: ranking.map((row) => row.candidate),
                datasets: [
                    { label: "Similarity", data: ranking.map((row) => row.similarity), backgroundColor: chartColors.primary },
                    { label: "Skill Match", data: ranking.map((row) => row.skill_match), backgroundColor: chartColors.warning }
                ]
            },
            options: baseOptions("Similarity vs Skill Match")
        });
    }

    const missingCanvas = document.getElementById("missingSkillsChart");
    if (missingCanvas) {
        new Chart(missingCanvas, {
            type: "bar",
            data: {
                labels: data.missingSkills.map((item) => item.skill),
                datasets: [{ label: "Missing Count", data: data.missingSkills.map((item) => item.count), backgroundColor: chartColors.danger }]
            },
            options: baseOptions("Missing Skills")
        });
    }
}

async function loadAnalyticsCharts() {
    const data = await fetchChartData();
    const scoreValues = (data.scores || []).map((item) => item.final_score);
    const skillValues = (data.scores || []).map((item) => item.skill_match);
    const scoreDistribution = histogram(scoreValues);
    const skillDistribution = histogram(skillValues);

    const skillMatchCanvas = document.getElementById("skillMatchChart");
    if (skillMatchCanvas) {
        new Chart(skillMatchCanvas, {
            type: "line",
            data: {
                labels: skillDistribution.labels,
                datasets: [{ label: "Skill Match Distribution", data: skillDistribution.values, borderColor: chartColors.success, backgroundColor: "#22c55e33", fill: true }]
            },
            options: baseOptions("Skill Match Distribution")
        });
    }

    const topSkillsCanvas = document.getElementById("topSkillsChart");
    if (topSkillsCanvas) {
        new Chart(topSkillsCanvas, {
            type: "bar",
            data: {
                labels: data.topSkills.map((item) => item.skill),
                datasets: [{ label: "Frequency", data: data.topSkills.map((item) => item.count), backgroundColor: chartColors.primary }]
            },
            options: baseOptions("Top Skills")
        });
    }

    const technologyCanvas = document.getElementById("technologyChart");
    if (technologyCanvas) {
        new Chart(technologyCanvas, {
            type: "bar",
            data: {
                labels: scoreDistribution.labels,
                datasets: [{ label: "Score Distribution", data: scoreDistribution.values, backgroundColor: chartColors.warning }]
            },
            options: baseOptions("Technology Distribution")
        });
    }
}
