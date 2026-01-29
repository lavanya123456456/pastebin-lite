from django.shortcuts import render

# Create your views here.
import json
from django.http import JsonResponse, HttpResponse, HttpResponseNotFound
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from datetime import timedelta
from .models import Paste

@csrf_exempt
def health(request):
    return JsonResponse({"status": "ok"})

@csrf_exempt
def create_paste(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=400)

    data = json.loads(request.body)
    content = data.get("content")
    ttl = data.get("ttl")
    max_views = data.get("max_views")

    expires_at = None
    if ttl:
        expires_at = timezone.now() + timedelta(seconds=ttl)

    paste = Paste.objects.create(
        content=content,
        expires_at=expires_at,
        max_views=max_views
    )

    return JsonResponse({"id": str(paste.id)})

def get_paste(request, paste_id):
    try:
        paste = Paste.objects.get(id=paste_id)
    except Paste.DoesNotExist:
        return HttpResponseNotFound()

    if paste.is_expired():
        return HttpResponseNotFound()

    paste.views += 1
    paste.save()

    return JsonResponse({"content": paste.content})

def paste_view(request, paste_id):
    try:
        paste = Paste.objects.get(id=paste_id)
    except Paste.DoesNotExist:
        return HttpResponseNotFound()

    if paste.is_expired():
        return HttpResponseNotFound()

    paste.views += 1
    paste.save()

    return HttpResponse(f"<pre>{paste.content}</pre>")
