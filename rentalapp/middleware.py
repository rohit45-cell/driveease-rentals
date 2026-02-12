from django.shortcuts import redirect
from django.contrib import messages
from django.utils import timezone
from datetime import datetime
from django.conf import settings

class SessionTimeoutMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        if request.user.is_authenticated:
            last_activity = request.session.get('last_activity')
            now = timezone.now()
            
            if last_activity:
                last_activity = datetime.fromisoformat(last_activity)
                elapsed_time = (now - last_activity).total_seconds()
                
                if elapsed_time > settings.SESSION_COOKIE_AGE:
                    from django.contrib.auth import logout
                    logout(request)
                    messages.info(request, 'Your session has expired. Please login again.')
                    return redirect('login')
            
            request.session['last_activity'] = now.isoformat()
        
        response = self.get_response(request)
        return response