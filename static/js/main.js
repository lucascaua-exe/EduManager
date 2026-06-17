(function () {
    'use strict';

    var STORAGE_KEY = 'edumanager-sidebar-collapsed';

    function initScrollReveal() {
        var prefersReduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
        var items = document.querySelectorAll('.animate-in');

        if (prefersReduced || !items.length) {
            items.forEach(function (el) { el.classList.add('is-visible'); });
            return;
        }

        if (!('IntersectionObserver' in window)) {
            items.forEach(function (el) { el.classList.add('is-visible'); });
            return;
        }

        var observer = new IntersectionObserver(function (entries) {
            entries.forEach(function (entry) {
                if (entry.isIntersecting) {
                    entry.target.classList.add('is-visible');
                    observer.unobserve(entry.target);
                }
            });
        }, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });

        items.forEach(function (el) { observer.observe(el); });
    }

    function initActiveNav() {
        var path = window.location.pathname;
        var links = document.querySelectorAll('.app-sidebar__link[href], .navbar-edumanager .nav-link[href]');
        var bestMatch = null;
        var bestLength = -1;

        links.forEach(function (link) {
            link.classList.remove('active');
            var href = link.getAttribute('href');
            if (!href || href === '#') return;

            var matches = path === href || (href !== '/' && path.startsWith(href));
            if (matches && href.length > bestLength) {
                bestMatch = link;
                bestLength = href.length;
            }
        });

        if (bestMatch) bestMatch.classList.add('active');
    }

    function isDesktop() {
        return window.matchMedia('(min-width: 992px)').matches;
    }

    function initSidebar() {
        var shell = document.querySelector('.app-shell');
        if (!shell) return;

        var collapseBtn = document.getElementById('sidebarCollapse');
        var openBtn = document.getElementById('sidebarOpen');
        var closeBtn = document.getElementById('sidebarClose');
        var backdrop = document.getElementById('sidebarBackdrop');

        function setCollapsed(collapsed) {
            shell.classList.toggle('sidebar-collapsed', collapsed);
            if (collapseBtn) {
                collapseBtn.setAttribute('aria-pressed', collapsed ? 'true' : 'false');
                collapseBtn.setAttribute('aria-label', collapsed ? 'Expandir menu' : 'Recolher menu');
                var icon = collapseBtn.querySelector('i');
                if (icon) {
                    icon.className = collapsed ? 'bi bi-layout-sidebar' : 'bi bi-layout-sidebar-inset';
                }
            }
            if (isDesktop()) {
                try {
                    localStorage.setItem(STORAGE_KEY, collapsed ? '1' : '0');
                } catch (e) { /* ignore */ }
            }
        }

        function openMobile() {
            shell.classList.add('sidebar-open');
            document.body.style.overflow = 'hidden';
        }

        function closeMobile() {
            shell.classList.remove('sidebar-open');
            document.body.style.overflow = '';
        }

        if (isDesktop()) {
            try {
                if (localStorage.getItem(STORAGE_KEY) === '1') {
                    setCollapsed(true);
                }
            } catch (e) { /* ignore */ }
        }

        if (collapseBtn) {
            collapseBtn.addEventListener('click', function () {
                setCollapsed(!shell.classList.contains('sidebar-collapsed'));
            });
        }

        if (openBtn) {
            openBtn.addEventListener('click', openMobile);
        }

        if (closeBtn) {
            closeBtn.addEventListener('click', closeMobile);
        }

        if (backdrop) {
            backdrop.addEventListener('click', closeMobile);
        }

        document.querySelectorAll('.app-sidebar__link').forEach(function (link) {
            link.addEventListener('click', function () {
                if (!isDesktop()) closeMobile();
            });
        });

        window.addEventListener('resize', function () {
            if (isDesktop()) {
                closeMobile();
            } else {
                shell.classList.remove('sidebar-collapsed');
            }
        });

        document.addEventListener('keydown', function (event) {
            if (event.key === 'Escape') closeMobile();
        });
    }

    function initDataTables() {
        if (typeof $.fn === 'undefined' || !$.fn.DataTable) return;

        $('.datatable').each(function () {
            if ($.fn.DataTable.isDataTable(this)) return;

            $(this).DataTable({
                language: {
                    url: 'https://cdn.datatables.net/plug-ins/1.13.7/i18n/pt-BR.json',
                },
                pageLength: 25,
                responsive: true,
                deferRender: true,
                dom: '<"row align-items-center mb-3"<"col-sm-6"l><"col-sm-6"f>>rt<"row mt-3"<"col-sm-6"i><"col-sm-6"p>>',
            });
        });
    }

    function initAlerts() {
        document.querySelectorAll('.alert-dismissible').forEach(function (alert) {
            setTimeout(function () {
                var closeBtn = alert.querySelector('.btn-close');
                if (closeBtn) closeBtn.click();
            }, 5000);
        });
    }

    document.addEventListener('DOMContentLoaded', function () {
        initScrollReveal();
        initSidebar();
        initActiveNav();
        initDataTables();
        initAlerts();
    });
})();
