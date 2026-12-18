/**
 * DataPulse frontend utilities and Chart.js initialization.
 */

document.addEventListener('DOMContentLoaded', function () {
    initUploadForm();
});

var MAX_UPLOAD_BYTES = 20 * 1024 * 1024;

function formatFileSize(bytes) {
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
    return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
}

function validateCsvFile(file) {
    if (!file) return 'Choose a CSV file to analyze.';
    var name = (file.name || '').toLowerCase();
    if (!name.endsWith('.csv')) return 'Only CSV files are accepted.';
    if (!file.size) return 'The selected file is empty.';
    if (file.size > MAX_UPLOAD_BYTES) return 'File exceeds the 20 MB limit.';
    return '';
}

function initUploadForm() {
    var dropzone = document.getElementById('dropzone');
    var fileInput = document.getElementById('file-input');
    var fileName = document.getElementById('file-name');
    var fileSize = document.getElementById('file-size');
    var prompt = document.getElementById('upload-prompt');
    var selected = document.getElementById('upload-selected');
    var feedback = document.getElementById('upload-feedback');
    var form = document.getElementById('upload-form');
    var btn = document.getElementById('analyze-btn');
    var replaceBtn = document.getElementById('replace-file');
    var clearBtn = document.getElementById('clear-file');
    var applying = false;

    if (!dropzone || !fileInput || !btn) return;

    btn.disabled = true;

    function showFeedback(message, kind) {
        if (!feedback) return;
        feedback.textContent = message || '';
        feedback.className = 'upload-feedback' + (kind ? ' is-' + kind : '');
    }

    function clearSelection() {
        fileInput.value = '';
        if (fileName) fileName.textContent = '';
        if (fileSize) fileSize.textContent = '';
        dropzone.classList.remove('has-file');
        if (prompt) prompt.hidden = false;
        if (selected) selected.hidden = true;
        btn.disabled = true;
        btn.textContent = 'Analyze Dataset';
    }

    function applyFile(file) {
        if (applying) return;
        var message = validateCsvFile(file);
        if (message) {
            clearSelection();
            showFeedback(message, 'error');
            return;
        }
        applying = true;
        try {
            if (!fileInput.files.length || fileInput.files[0] !== file) {
                var transfer = new DataTransfer();
                transfer.items.add(file);
                fileInput.files = transfer.files;
            }
        } finally {
            applying = false;
        }
        if (fileName) fileName.textContent = file.name;
        if (fileSize) fileSize.textContent = formatFileSize(file.size);
        dropzone.classList.add('has-file');
        if (prompt) prompt.hidden = true;
        if (selected) selected.hidden = false;
        btn.disabled = false;
        showFeedback('', '');
    }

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
        if (files.length > 0) applyFile(files[0]);
    });

    fileInput.addEventListener('change', function () {
        if (fileInput.files.length > 0) applyFile(fileInput.files[0]);
    });

    if (replaceBtn) {
        replaceBtn.addEventListener('click', function () {
            fileInput.click();
        });
    }

    if (clearBtn) {
        clearBtn.addEventListener('click', function () {
            clearSelection();
            showFeedback('File removed. Choose another CSV to continue.', '');
        });
    }

    if (form) {
        form.addEventListener('submit', function (e) {
            var file = fileInput.files[0];
            var message = validateCsvFile(file);
            if (message) {
                e.preventDefault();
                showFeedback(message, 'error');
                btn.disabled = true;
                return;
            }
            btn.textContent = 'Analyzing…';
            btn.disabled = true;
            form.setAttribute('aria-busy', 'true');
            dropzone.classList.add('is-busy');
            showFeedback('Analyzing the dataset. The dashboard opens when processing finishes.', 'loading');
        });
    }
}

function labelLocalBounds(align, baseline, width, height) {
    var x0 = -width / 2;
    var x1 = width / 2;
    var y0 = -height / 2;
    var y1 = height / 2;
    if (align === 'right') {
        x0 = -width;
        x1 = 0;
    } else if (align === 'left') {
        x0 = 0;
        x1 = width;
    }
    if (baseline === 'top') {
        y0 = 0;
        y1 = height;
    } else if (baseline === 'bottom') {
        y0 = -height;
        y1 = 0;
    }
    return { x0: x0, x1: x1, y0: y0, y1: y1 };
}

function axisLabelIndex(chart, evt) {
    var xScale = chart.scales && chart.scales.x;
    if (!xScale || typeof xScale.getLabelItems !== 'function') return -1;
    if (evt.x == null || evt.y == null) return -1;

    var items = xScale.getLabelItems();
    var ctx = chart.ctx;
    var pad = 8;
    var i;
    for (i = 0; i < items.length; i++) {
        var item = items[i];
        var anchor = item.options && item.options.translation;
        if (!anchor || !item.label) continue;
        ctx.save();
        ctx.font = item.font && item.font.string ? item.font.string : '12px sans-serif';
        var width = ctx.measureText(String(item.label)).width;
        ctx.restore();
        var height = (item.font && item.font.size) || 12;
        var rot = (item.options && item.options.rotation) || 0;
        var dx = evt.x - anchor[0];
        var dy = evt.y - anchor[1];
        var cos = Math.cos(-rot);
        var sin = Math.sin(-rot);
        var lx = dx * cos - dy * sin;
        var ly = dx * sin + dy * cos;
        var box = labelLocalBounds(item.options.textAlign, item.options.textBaseline, width, height);
        if (lx >= box.x0 - pad && lx <= box.x1 + pad && ly >= box.y0 - pad && ly <= box.y1 + pad) {
            return i;
        }
    }
    return -1;
}

function axisColumnIndex(chart, evt) {
    var xScale = chart.scales && chart.scales.x;
    var area = chart.chartArea;
    var labels = chart.data.labels || [];
    if (!xScale || !area || !labels.length) return -1;
    if (evt.x == null || evt.y == null) return -1;
    if (evt.y < area.bottom || evt.y > chart.height) return -1;
    if (evt.x < xScale.left || evt.x > xScale.right) return -1;

    var raw = xScale.getValueForPixel(evt.x);
    if (typeof raw !== 'number' || isNaN(raw)) return -1;
    var index = Math.round(raw);
    if (index < 0 || index >= labels.length) return -1;
    return index;
}

function showCategoryValues(chart, index, evt) {
    var active = [];
    chart.data.datasets.forEach(function (dataset, datasetIndex) {
        var meta = chart.getDatasetMeta(datasetIndex);
        if (!meta || meta.hidden) return;
        if (!dataset.data || dataset.data[index] == null) return;
        active.push({ datasetIndex: datasetIndex, index: index });
    });
    if (!active.length) return;

    chart.$axisLabelActive = true;
    chart.$axisLabelIndex = index;
    chart.setActiveElements(active);
    if (chart.tooltip) {
        chart.tooltip.setActiveElements(active, { x: evt.x, y: evt.y });
    }
    chart.update('none');
}

function clearAxisValues(chart) {
    if (!chart.$axisLabelActive) return;
    chart.$axisLabelActive = false;
    chart.$axisLabelIndex = -1;
    chart.setActiveElements([]);
    if (chart.tooltip) chart.tooltip.setActiveElements([], { x: 0, y: 0 });
    chart.update('none');
}

var axisLabelValues = {
    id: 'axisLabelValues',
    afterEvent: function (chart, args) {
        var evt = args.event;
        if (!evt || args.replay) return;

        if (evt.type === 'mouseout') {
            chart.canvas.style.cursor = 'default';
            clearAxisValues(chart);
            return;
        }
        if (evt.type !== 'mousemove' && evt.type !== 'click') return;

        var barHits = chart.getElementsAtEventForMode(
            evt,
            'nearest',
            { intersect: true },
            true
        );
        var overBar = barHits.length > 0 && evt.y < chart.chartArea.bottom;
        var index = overBar ? -1 : axisLabelIndex(chart, evt);
        if (index < 0 && !overBar) index = axisColumnIndex(chart, evt);
        var overLabel = index >= 0;

        if (overLabel) {
            chart.canvas.style.cursor = 'pointer';
            showCategoryValues(chart, index, evt);
            return;
        }

        chart.canvas.style.cursor = barHits.length ? 'pointer' : 'default';
        if (chart.$axisLabelActive) {
            chart.$axisLabelActive = false;
            chart.$axisLabelIndex = -1;
            if (!barHits.length) {
                chart.setActiveElements([]);
                if (chart.tooltip) chart.tooltip.setActiveElements([], { x: 0, y: 0 });
                chart.update('none');
            }
        }

        if (evt.type === 'click' && barHits.length) {
            var clicked = barHits.map(function (hit) {
                return { datasetIndex: hit.datasetIndex, index: hit.index };
            });
            chart.setActiveElements(clicked);
            if (chart.tooltip) {
                chart.tooltip.setActiveElements(clicked, { x: evt.x, y: evt.y });
            }
            chart.update('none');
        }
    }
};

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
        },
        plugins: [axisLabelValues]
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
        },
        plugins: [axisLabelValues]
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
        },
        plugins: [axisLabelValues]
    });
}
