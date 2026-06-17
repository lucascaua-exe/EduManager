(function () {
    'use strict';

    function showAlert(message) {
        var alertEl = document.getElementById('reportsAlert');
        if (!alertEl) return;
        alertEl.textContent = message;
        alertEl.classList.remove('d-none');
        alertEl.classList.add('is-visible');
        clearTimeout(showAlert._timer);
        showAlert._timer = setTimeout(function () {
            alertEl.classList.add('d-none');
            alertEl.classList.remove('is-visible');
        }, 4000);
    }

    function initReportCards() {
        document.querySelectorAll('.reports-select').forEach(function (select) {
            var button = document.querySelector('.reports-download[data-select="' + select.id + '"]');
            if (!button) return;

            function syncButton() {
                button.disabled = !select.value;
            }

            select.addEventListener('change', syncButton);
            syncButton();
        });

        document.querySelectorAll('.reports-download').forEach(function (button) {
            button.addEventListener('click', function () {
                var selectId = button.getAttribute('data-select');
                var select = document.getElementById(selectId);
                if (!select || !select.value) {
                    showAlert('Selecione uma opção antes de baixar o relatório.');
                    return;
                }

                button.disabled = true;
                button.innerHTML = '<span class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>Gerando...';

                window.location.href = select.value;

                setTimeout(function () {
                    button.disabled = !select.value;
                    button.innerHTML = '<i class="bi bi-download"></i> Baixar PDF';
                }, 2500);
            });
        });
    }

    document.addEventListener('DOMContentLoaded', initReportCards);
})();
