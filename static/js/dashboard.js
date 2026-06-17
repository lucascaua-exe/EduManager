(function () {
    'use strict';

    var COLORS = {
        primary: '#004A80',
        primaryLight: '#0066A8',
        secondary: '#00A896',
        secondaryLight: '#00C2B3',
        accent: '#48CAE4',
        success: '#00A896',
        warning: '#F4A261',
        danger: '#E63946',
        muted: '#5A7184',
        palette: ['#004A80', '#00A896', '#48CAE4', '#0066A8', '#00C2B3', '#F4A261', '#E63946', '#5A7184'],
    };

    function readChartData() {
        var node = document.getElementById('dashboard-chart-data');
        if (!node) return null;
        try {
            return JSON.parse(node.textContent);
        } catch (e) {
            return null;
        }
    }

    function animateCounters() {
        var prefersReduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
        var counters = document.querySelectorAll('.dashboard-kpi__value[data-count]');

        counters.forEach(function (el) {
            var target = parseInt(el.getAttribute('data-count'), 10) || 0;

            if (prefersReduced) {
                el.textContent = target.toLocaleString('pt-BR');
                return;
            }

            var duration = 900;
            var start = performance.now();

            function tick(now) {
                var progress = Math.min((now - start) / duration, 1);
                var eased = 1 - Math.pow(1 - progress, 3);
                var value = Math.round(target * eased);
                el.textContent = value.toLocaleString('pt-BR');
                if (progress < 1) requestAnimationFrame(tick);
            }

            requestAnimationFrame(tick);
        });
    }

    function animateMetricBars() {
        var bars = document.querySelectorAll('.dashboard-metric__bar span');
        bars.forEach(function (bar) {
            var width = bar.style.width;
            bar.style.width = '0%';
            requestAnimationFrame(function () {
                bar.style.width = width;
            });
        });
    }

    function baseChartOptions() {
        return {
            responsive: true,
            maintainAspectRatio: false,
            animation: {
                duration: 900,
                easing: 'easeOutQuart',
            },
            plugins: {
                legend: {
                    labels: {
                        color: COLORS.muted,
                        font: { family: 'Plus Jakarta Sans', weight: '600', size: 12 },
                        boxWidth: 12,
                        boxHeight: 12,
                        useBorderRadius: true,
                        borderRadius: 3,
                    },
                },
                tooltip: {
                    backgroundColor: 'rgba(15, 39, 68, 0.92)',
                    titleFont: { family: 'Plus Jakarta Sans', weight: '700' },
                    bodyFont: { family: 'Plus Jakarta Sans' },
                    padding: 12,
                    cornerRadius: 8,
                },
            },
        };
    }

    function initCharts(data) {
        if (typeof Chart === 'undefined' || !data) return;

        Chart.defaults.font.family = 'Plus Jakarta Sans, Segoe UI, system-ui, sans-serif';
        Chart.defaults.color = COLORS.muted;

        var barCtx = document.getElementById('chartMatriculasCurso');
        if (barCtx) {
            new Chart(barCtx, {
                type: 'bar',
                data: {
                    labels: data.matriculas_curso.labels,
                    datasets: [{
                        label: 'Matrículas',
                        data: data.matriculas_curso.values,
                        backgroundColor: COLORS.palette.map(function (c) { return c + 'CC'; }),
                        borderColor: COLORS.palette,
                        borderWidth: 1.5,
                        borderRadius: 8,
                        borderSkipped: false,
                    }],
                },
                options: Object.assign(baseChartOptions(), {
                    plugins: { legend: { display: false } },
                    scales: {
                        x: {
                            grid: { display: false },
                            ticks: { maxRotation: 35, minRotation: 0 },
                        },
                        y: {
                            beginAtZero: true,
                            grid: { color: 'rgba(0, 74, 128, 0.08)' },
                            ticks: { precision: 0 },
                        },
                    },
                }),
            });
        }

        function doughnutChart(id, labels, values, colors) {
            var ctx = document.getElementById(id);
            if (!ctx) return;
            new Chart(ctx, {
                type: 'doughnut',
                data: {
                    labels: labels,
                    datasets: [{
                        data: values,
                        backgroundColor: colors,
                        borderColor: '#fff',
                        borderWidth: 2,
                        hoverOffset: 6,
                    }],
                },
                options: Object.assign(baseChartOptions(), {
                    cutout: '68%',
                    plugins: {
                        legend: { position: 'bottom' },
                    },
                }),
            });
        }

        doughnutChart(
            'chartSituacao',
            data.situacao_academica.labels,
            data.situacao_academica.values,
            [COLORS.success, COLORS.danger, COLORS.warning]
        );

        doughnutChart(
            'chartTurnos',
            data.turmas_turno.labels,
            data.turmas_turno.values,
            COLORS.palette
        );

        doughnutChart(
            'chartTiposAvaliacao',
            data.avaliacoes_tipo.labels,
            data.avaliacoes_tipo.values,
            COLORS.palette
        );

        doughnutChart(
            'chartMatriculasStatus',
            data.matriculas_status.labels,
            data.matriculas_status.values,
            [COLORS.primary, COLORS.warning, COLORS.secondary, COLORS.danger]
        );

        var lineCtx = document.getElementById('chartMediasMes');
        if (lineCtx) {
            new Chart(lineCtx, {
                type: 'line',
                data: {
                    labels: data.notas_mes.labels,
                    datasets: [{
                        label: 'Média mensal',
                        data: data.notas_mes.medias,
                        borderColor: COLORS.primary,
                        backgroundColor: 'rgba(0, 74, 128, 0.12)',
                        fill: true,
                        tension: 0.4,
                        pointBackgroundColor: '#fff',
                        pointBorderColor: COLORS.secondary,
                        pointBorderWidth: 2,
                        pointRadius: 5,
                        pointHoverRadius: 7,
                    }],
                },
                options: Object.assign(baseChartOptions(), {
                    scales: {
                        x: { grid: { display: false } },
                        y: {
                            min: 0,
                            max: 10,
                            grid: { color: 'rgba(0, 74, 128, 0.08)' },
                        },
                    },
                }),
            });
        }
    }

    document.addEventListener('DOMContentLoaded', function () {
        animateCounters();
        animateMetricBars();
        initCharts(readChartData());
    });
})();
