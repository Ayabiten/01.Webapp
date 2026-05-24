import logging
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from qualys_api.tags import QualysTags
from .models import ApiRequest, QualysSettings
from .extractor import TagExtractor

logger = logging.getLogger(__name__)

@login_required
def dashboard(request):
    """
    Main view for the Qualys Tags Dashboard.
    """
    search_query = request.GET.get('q', '')
    tags_service = QualysTags()
    context = {}
    
    # Simple search filter
    filters = None
    if search_query:
        filters = {
            "Criteria": [{"field": "name", "operator": "CONTAINS", "value": search_query}]
        }

    try:
        response = tags_service.search_tags(filters=filters)
        tags_list = response.get('ServiceResponse', {}).get('data', [])
        context['tags'] = tags_list
        context['api_connected'] = True
    except Exception as e:
        logger.error(f"Failed to fetch tags: {e}")
        context['api_connected'] = False
        context['tags'] = []
        context['error_message'] = f"API Error: {str(e)}"

    # Add recent logs
    context['recent_logs'] = ApiRequest.objects.all()[:10]
    context['total_count'] = len(context['tags'])
    context['search_query'] = search_query
    
    return render(request, 'tags/dashboard.html', context)

@login_required
def create_tag(request):
    if request.method == "POST":
        name = request.POST.get('name')
        description = request.POST.get('description')
        
        tags_service = QualysTags()
        try:
            tags_service.create_tag({"name": name, "description": description})
            messages.success(request, f"Tag '{name}' created successfully.")
            return redirect('tags:dashboard')
        except Exception as e:
            messages.error(request, f"Failed to create tag: {str(e)}")
            
    return render(request, 'tags/manage_tag.html', {'action': 'Create'})

@login_required
def edit_tag(request, tag_id):
    tags_service = QualysTags()
    if request.method == "POST":
        name = request.POST.get('name')
        try:
            tags_service.update_tag(tag_id, {"name": name})
            messages.success(request, f"Tag updated successfully.")
            return redirect('tags:dashboard')
        except Exception as e:
            messages.error(request, f"Failed to update tag: {str(e)}")
    
    return render(request, 'tags/manage_tag.html', {'action': 'Edit', 'tag_id': tag_id})

@login_required
def delete_tag(request, tag_id):
    if request.method == "POST":
        tags_service = QualysTags()
        try:
            tags_service.delete_tag(tag_id)
            messages.success(request, "Tag deleted successfully.")
        except Exception as e:
            messages.error(request, f"Failed to delete tag: {str(e)}")
    return redirect('tags:dashboard')

@login_required
def extract_tags(request):
    """Triggers the dynamic extraction move to SQLite."""
    tags_service = QualysTags()
    try:
        response = tags_service.list_tags()
        tags_list = response.get('ServiceResponse', {}).get('data', [])
        count = TagExtractor.extract_and_save(tags_list)
        messages.success(request, f"Successfully extracted {count} tags into the 'tags' table.")
    except Exception as e:
        messages.error(request, f"Extraction failed: {str(e)}")
    return redirect('tags:dashboard')

@login_required
def request_logs(request):
    logs = ApiRequest.objects.all()
    return render(request, 'tags/logs.html', {'logs': logs})

@login_required
def manage_settings(request):
    """View to update Qualys API credentials."""
    settings = QualysSettings.objects.first()
    if request.method == "POST":
        base_url = request.POST.get('base_url')
        username = request.POST.get('username')
        password = request.POST.get('password')
        api_key = request.POST.get('api_key')
        
        if settings:
            settings.base_url = base_url
            settings.username = username
            settings.password = password
            settings.api_key = api_key
            settings.save()
        else:
            QualysSettings.objects.create(
                base_url=base_url,
                username=username,
                password=password,
                api_key=api_key
            )
        messages.success(request, "Qualys settings updated successfully.")
        return redirect('tags:dashboard')

    return render(request, 'tags/settings.html', {'settings': settings})
