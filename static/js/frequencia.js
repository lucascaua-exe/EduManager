(function () {
    'use strict';

    function initFrequencia() {
        var form = document.getElementById('frequenciaForm');
        var list = document.getElementById('frequencyStudentList');
        var counter = document.getElementById('frequencyCounter');
        var dateInput = form ? form.querySelector('input[type="date"]') : null;

        if (!form || !list) return;

        var cards = list.querySelectorAll('.frequency-student');

        function updateCard(card, checked) {
            card.classList.toggle('is-present', checked);
            card.classList.toggle('is-absent', !checked);
        }

        function updateCounter() {
            if (!counter) return;
            var presentes = 0;
            var faltas = 0;
            cards.forEach(function (card) {
                var input = card.querySelector('.frequency-student__input');
                if (input && input.checked) presentes += 1;
                else faltas += 1;
            });
            counter.querySelector('.frequency-counter__presentes strong').textContent = presentes;
            counter.querySelector('.frequency-counter__faltas strong').textContent = faltas;
        }

        cards.forEach(function (card) {
            var input = card.querySelector('.frequency-student__input');
            if (!input) return;

            input.addEventListener('change', function () {
                updateCard(card, input.checked);
                updateCounter();
            });
        });

        var btnTodos = document.getElementById('btnMarcarTodos');
        var btnNenhum = document.getElementById('btnDesmarcarTodos');
        var btnHoje = document.getElementById('btnDataHoje');

        if (btnTodos) {
            btnTodos.addEventListener('click', function () {
                cards.forEach(function (card) {
                    var input = card.querySelector('.frequency-student__input');
                    if (input) {
                        input.checked = true;
                        updateCard(card, true);
                    }
                });
                updateCounter();
            });
        }

        if (btnNenhum) {
            btnNenhum.addEventListener('click', function () {
                cards.forEach(function (card) {
                    var input = card.querySelector('.frequency-student__input');
                    if (input) {
                        input.checked = false;
                        updateCard(card, false);
                    }
                });
                updateCounter();
            });
        }

        if (btnHoje && dateInput) {
            btnHoje.addEventListener('click', function () {
                var hoje = new Date();
                var mes = String(hoje.getMonth() + 1).padStart(2, '0');
                var dia = String(hoje.getDate()).padStart(2, '0');
                dateInput.value = hoje.getFullYear() + '-' + mes + '-' + dia;
                reloadForDate(dateInput.value);
            });
        }

        if (dateInput) {
            dateInput.addEventListener('change', function () {
                if (dateInput.value) reloadForDate(dateInput.value);
            });
        }

        function reloadForDate(value) {
            var url = new URL(window.location.href);
            url.searchParams.set('data', value);
            window.location.href = url.toString();
        }

        updateCounter();
    }

    document.addEventListener('DOMContentLoaded', initFrequencia);
})();
