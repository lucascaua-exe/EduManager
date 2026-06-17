from django.http import JsonResponse


def health(request):
    """Endpoint público para health checks (Railway, Docker, load balancers)."""
    return JsonResponse({'status': 'ok'})
