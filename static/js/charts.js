Chart.defaults.font.family = "Inter, sans-serif";
Chart.defaults.color = "#6b7280";

window.initAcademicTrendChart = function (
    canvasId,
    labels,
    dataOne,
    dataTwo,
    config = {}
) {
    const canvas = document.getElementById(canvasId);
    if (!canvas) return;

    new Chart(canvas, {
        type: "line",
        data: {
            labels,
            datasets: [
                {
                    label: config.labelOne || "Semester GPA",
                    data: dataOne,
                    borderColor: "#2563EB",
                    backgroundColor: "rgba(37,99,235,.14)",
                    borderWidth: 3,
                    fill: true,
                    tension: 0.45,
                    pointRadius: 4,
                    pointHoverRadius: 6,
                    pointBackgroundColor: "#2563EB",
                    spanGaps: true
                },
                {
                    label: config.labelTwo || "Average Course Score",
                    data: dataTwo,
                    borderColor: "#EC4899",
                    backgroundColor: "rgba(236,72,153,.1)",
                    borderWidth: 2,
                    tension: 0.45,
                    fill: false,
                    pointRadius: 3,
                    spanGaps: true
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            animation: {
                duration: 900,
                easing: "easeOutQuart"
            },
            plugins: {
                legend: { display: true, position: "top" },
                tooltip: { mode: "index", intersect: false }
            },
            interaction: {
                mode: "index",
                intersect: false
            },
            scales: {
                x: {
                    grid: { color: "rgba(148,163,184,.15)" }
                },
                y: {
                    min: 0,
                    max: 5,
                    ticks: { stepSize: 1 },
                    grid: { color: "rgba(148,163,184,.15)" }
                }
            }
        }
    });
};

/**
 * Update row grade calculation in editable table
 * Calculates total score and grade based on component scores
 * @param {HTMLElement} row - The table row element
 */
window.updateRowGrade = function(row) {
    const inputs = row.querySelectorAll('input[type="number"]');
    
    if (inputs.length < 5) return; // Need all 5 score components
    
    const scores = {
        assignment: parseFloat(inputs[0].value) || 0,
        attendance: parseFloat(inputs[1].value) || 0,
        mid_semester: parseFloat(inputs[2].value) || 0,
        quiz: parseFloat(inputs[3].value) || 0,
        exam_score: parseFloat(inputs[4].value) || 0,
    };
    
    // Calculate total
    const total = scores.assignment + scores.attendance + scores.mid_semester + 
                  scores.quiz + scores.exam_score;
    
    // Calculate grade
    let grade = '-';
    if (total >= 70) {
        grade = 'A';
    } else if (total >= 60) {
        grade = 'B';
    } else if (total >= 50) {
        grade = 'C';
    } else if (total >= 45) {
        grade = 'D';
    } else if (total >= 40) {
        grade = 'E';
    } else {
        grade = 'F';
    }
    
    // Update total cell
    const totalCell = row.querySelector('.total-cell');
    if (totalCell) {
        // Only show total if at least one input has a value
        if (Object.values(scores).some(s => s > 0)) {
            totalCell.textContent = total.toFixed(1);
        } else {
            totalCell.textContent = '-';
        }
    }
    
    // Update grade cell
    const gradeCell = row.querySelector('.grade-cell');
    if (gradeCell) {
        gradeCell.innerHTML = '';
        if (total > 0 || Object.values(scores).some(s => s > 0)) {
            const badge = document.createElement('span');
            badge.className = `grade-badge grade-${grade.toLowerCase()}`;
            badge.textContent = grade;
            gradeCell.appendChild(badge);
        }
    }
};

/**
 * Show toast notification
 * @param {string} message - The message to display
 * @param {string} type - Type: 'success', 'error', 'warning', 'info'
 * @param {number} duration - Duration in ms (default 3000)
 */
window.showToast = function(message, type = 'info', duration = 3000) {
    const toast = document.getElementById("toast");
    if (!toast) return;

    toast.textContent = message;
    toast.className = `toast-notice show ${type}`;

    setTimeout(() => {
        toast.classList.remove("show");
    }, duration);
};
