/**
 * DataPulse frontend utilities and Chart.js initialization.
 */

document.addEventListener('DOMContentLoaded', function () {
    initUploadForm();
});

function initUploadForm() {
    const dropzone = document.getElementById('dropzone');
    const fileInput = document.getElementById('file-input');
    const fileName = document.getElementById('file-name');
    const form = document.getElementById('upload-form');
    const btn = document.getElementById('analyze-btn');

    if (!dropzone || !fileInput) return;

    ['dragenter', 'dragover'].forEach(function (event) {
        dropzone.addEventListener(event, function (e) {
            e.preventDefault();
            dropzone.classList.add('dragover');
        });
    });

    ['dragleave', 'drop'].forEach(function (event) {
        dropzone.addEventListener(event, function (e) {
            e.preventDefault();
            dropzone.classList.remove('dragover');
        });
    });

    dropzone.addEventListener('drop', function (e) {
        var files = e.dataTransfer.files;
        if (files.length > 0) {
            fileInput.files = files;
            fileName.textContent = files[0].name;
        }
    });

    fileInput.addEventListener('change', function () {
        if (fileInput.files.length > 0) {
            fileName.textContent = fileInput.files[0].name;
        }
    });

    if (form && btn) {
        form.addEventListener('submit', function () {
            btn.textContent = 'Analyzing...';
            btn.disabled = true;
        });
    }
}

function initDashboardCharts() {
    initQualityGauge();
    initMissingValuesChart();
    initNumericSummaryChart();
    initCorrelationChart();
}

function initQualityGauge() {
    var canvas = document.getElementById('quality-gauge-chart');
    if (!canvas) return;

    var score = parseFloat(canvas.dataset.score) || 0;
    var color = score >= 90 ? '#22c55e' : score >= 75 ? '#3b82f6' : score >= 60 ? '#f59e0b' : '#ef4444';

    new Chart(canvas, {
        type: 'doughnut',
        data: {
            labels: ['Score', 'Remaining'],
            datasets: [{
                data: [score, 100 - score],
                backgroundColor: [color, '#2d3f56'],
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            cutout: '75%',
            plugins: {
                legend: { display: false },
                tooltip: { enabled: false }
            }
        },
        plugins: [{
            id: 'centerText',
            afterDraw: function (chart) {
                var ctx = chart.ctx;
                var centerX = (chart.chartArea.left + chart.chartArea.right) / 2;
                var centerY = (chart.chartArea.top + chart.chartArea.bottom) / 2;
                ctx.save();
                ctx.font = 'bold 28px Segoe UI, sans-serif';
                ctx.fillStyle = '#e8edf4';
                ctx.textAlign = 'center';
                ctx.textBaseline = 'middle';
                ctx.fillText(score.toString(), centerX, centerY);
                ctx.restore();
            }
        }]
    });
}

function initMissingValuesChart() {
    var canvas = document.getElementById('missing-values-chart');
    if (!canvas) return;

    var columns, nullPcts;
    try {
        columns = JSON.parse(canvas.dataset.columns);
        nullPcts = JSON.parse(canvas.dataset.nullPcts);
    } catch (e) {
        return;
    }

    if (!columns.length) return;

    new Chart(canvas, {
        type: 'bar',
        data: {
            labels: columns,
            datasets: [{
                label: 'Null %',
                data: nullPcts,
                backgroundColor: nullPcts.map(function (v) {
                    return v > 20 ? 'rgba(239,68,68,0.7)' : v > 5 ? 'rgba(245,158,11,0.7)' : 'rgba(59,130,246,0.7)';
                }),
                borderRadius: 4
            }]
        },
        options: {
            responsive: true,
            plugins: { legend: { display: false } },
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100,
                    ticks: { color: '#94a3b8' },
                    grid: { color: '#2d3f56' }
                },
                x: {
                    ticks: { color: '#94a3b8', maxRotation: 45 },
                    grid: { display: false }
                }
            }
        }
    });
}

function initNumericSummaryChart() {
    var canvas = document.getElementById('numeric-summary-chart');
    if (!canvas) return;

    var columns, means;
    try {
        columns = JSON.parse(canvas.dataset.columns);
        means = JSON.parse(canvas.dataset.means);
    } catch (e) {
        return;
    }

    if (!columns.length) return;

    new Chart(canvas, {
        type: 'bar',
        data: {
            labels: columns,
            datasets: [{
                label: 'Mean',
                data: means,
                backgroundColor: 'rgba(59,130,246,0.7)',
                borderRadius: 4
            }]
        },
        options: {
            responsive: true,
            plugins: { legend: { display: false } },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: { color: '#94a3b8' },
                    grid: { color: '#2d3f56' }
                },
                x: {
                    ticks: { color: '#94a3b8' },
                    grid: { display: false }
                }
            }
        }
    });
}

function initCorrelationChart() {
    var canvas = document.getElementById('correlation-chart');
    if (!canvas) return;

    var correlations, numericCols;
    try {
        correlations = JSON.parse(canvas.dataset.correlations);
        numericCols = JSON.parse(canvas.dataset.numericCols);
    } catch (e) {
        return;
    }

    if (!correlations.length || numericCols.length < 2) return;

    var n = numericCols.length;
    var matrix = [];
    for (var i = 0; i < n; i++) {
        matrix[i] = [];
        for (var j = 0; j < n; j++) {
            matrix[i][j] = i === j ? 1 : 0;
        }
    }

    correlations.forEach(function (pair) {
        var a = numericCols.indexOf(pair.column_a);
        var b = numericCols.indexOf(pair.column_b);
        if (a >= 0 && b >= 0) {
            matrix[a][b] = pair.correlation;
            matrix[b][a] = pair.correlation;
        }
    });

    var flatData = [];
    for (var ri = 0; ri < n; ri++) {
        for (var ci = 0; ci < n; ci++) {
            flatData.push({
                x: numericCols[ci],
                y: numericCols[ri],
                v: matrix[ri][ci]
            });
        }
    }

    new Chart(canvas, {
        type: 'bar',
        data: {
            labels: numericCols,
            datasets: numericCols.map(function (col, idx) {
                return {
                    label: col,
                    data: matrix[idx],
                    backgroundColor: matrix[idx].map(function (v) {
                        var intensity = Math.abs(v);
                        return v >= 0
                            ? 'rgba(59,130,246,' + (0.2 + intensity * 0.8) + ')'
                            : 'rgba(239,68,68,' + (0.2 + intensity * 0.8) + ')';
                    })
                };
            })
        },
        options: {
            responsive: true,
            scales: {
                x: { stacked: false, ticks: { color: '#94a3b8' }, grid: { display: false } },
                y: { stacked: false, min: -1, max: 1, ticks: { color: '#94a3b8' }, grid: { color: '#2d3f56' } }
            },
            plugins: {
                legend: { display: true, labels: { color: '#94a3b8', boxWidth: 12 } }
            }
        }
    });
}
