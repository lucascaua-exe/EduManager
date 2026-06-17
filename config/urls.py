from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from config.views import health
from reports.views import dashboard

admin.site.site_header = 'EduManager — Administração'
admin.site.site_title = 'EduManager'
admin.site.index_title = 'Painel de Gestão Escolar'

urlpatterns = [
    path('health/', health, name='health'),
    path('admin/', admin.site.urls),
    path('', dashboard, name='dashboard'),
    path('conta/', include('accounts.urls')),
    path('academico/', include('academic.urls')),
    path('avaliacoes/', include('evaluations.urls')),
    path('relatorios/', include('reports.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
