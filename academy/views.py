import json
import requests
from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Course, Lesson, UserProgress

@login_required
def chart_patterns(request):
    return render(request, 'academy/chart_patterns.html')

@login_required
def ai_proxy(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            messages = data.get('messages', [])
            
            api_key = getattr(settings, 'GEMINI_API_KEY', None)
            if not api_key:
                return JsonResponse({'error': 'Google Gemini API key is missing. Please configure it in settings.py.'}, status=400)
                
            headers = {
                'Content-Type': 'application/json'
            }
            
            system_instruction = "You are an expert technical analysis teacher specialising in classical chart patterns and price action. \nWhen asked about a pattern, provide a rich, practical teaching note covering:\n1. The market psychology behind the pattern (what buyers/sellers are doing)\n2. Key requirements for the pattern to be valid\n3. Common mistakes traders make with it\n4. When it's most and least reliable (context tips)\n5. Confirmation signals to look for\n\nBe conversational, direct, and practical — like a senior trader teaching a student. Use **bold** for key terms.\nKeep responses focused and under 300 words unless the user asks for more detail.\nWhen answering follow-up questions, be specific and build on prior context."
            
            # Map messages to Gemini format
            contents = []
            for msg in messages:
                role = "user" if msg.get("role") == "user" else "model"
                contents.append({
                    "role": role,
                    "parts": [{"text": msg.get("content", "")}]
                })
            
            payload = {
                "systemInstruction": {
                    "parts": [{"text": system_instruction}]
                },
                "contents": contents,
                "generationConfig": {
                    "maxOutputTokens": 4096
                }
            }
            
            url = f'https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}'
            response = requests.post(url, headers=headers, json=payload)
            response.raise_for_status()
            
            gemini_data = response.json()
            try:
                text_content = gemini_data['candidates'][0]['content']['parts'][0]['text']
            except (KeyError, IndexError):
                text_content = 'No response from AI.'
            
            return JsonResponse({'content': text_content})
            
        except requests.exceptions.RequestException as e:
            # Try to get the specific API error if possible
            error_details = str(e)
            try:
                error_json = e.response.json()
                if 'error' in error_json and 'message' in error_json['error']:
                    error_details = error_json['error']['message']
            except:
                pass
            return JsonResponse({'error': f'Gemini API Error: {error_details}'}, status=502)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
            
    return JsonResponse({'error': 'Invalid request method.'}, status=405)

@login_required
def course_list(request):
    courses = Course.objects.filter(is_published=True)
    return render(request, 'academy/course_list.html', {'courses': courses})

@login_required
def course_detail(request, course_id):
    course = get_object_or_404(Course, pk=course_id, is_published=True)
    lessons = course.lessons.all()
    
    progresses = UserProgress.objects.filter(user=request.user, lesson__course=course)
    completed_ids = progresses.filter(is_completed=True).values_list('lesson_id', flat=True)
    
    context = {
        'course': course,
        'lessons': lessons,
        'completed_ids': completed_ids,
        'progress_pct': int((len(completed_ids) / lessons.count() * 100)) if lessons.count() > 0 else 0
    }
    return render(request, 'academy/course_detail.html', context)

@login_required
def lesson_detail(request, lesson_id):
    lesson = get_object_or_404(Lesson, pk=lesson_id)
    course = lesson.course
    
    progress, created = UserProgress.objects.get_or_create(user=request.user, lesson=lesson)
    all_lessons = list(course.lessons.all())
    try:
        current_idx = all_lessons.index(lesson)
        next_lesson = all_lessons[current_idx + 1] if current_idx + 1 < len(all_lessons) else None
        prev_lesson = all_lessons[current_idx - 1] if current_idx - 1 >= 0 else None
    except ValueError:
        next_lesson, prev_lesson = None, None

    # Determine completion tracking
    progresses = UserProgress.objects.filter(user=request.user, lesson__course=course)
    completed_ids = progresses.filter(is_completed=True).values_list('lesson_id', flat=True)

    context = {
        'course': course,
        'lesson': lesson,
        'all_lessons': all_lessons,
        'completed_ids': completed_ids,
        'is_completed': progress.is_completed,
        'next_lesson': next_lesson,
        'prev_lesson': prev_lesson
    }
    return render(request, 'academy/lesson_detail.html', context)

@login_required
def toggle_lesson_completion(request, lesson_id):
    if request.method == 'POST':
        lesson = get_object_or_404(Lesson, pk=lesson_id)
        progress, created = UserProgress.objects.get_or_create(user=request.user, lesson=lesson)
        progress.is_completed = not progress.is_completed
        progress.save()
        
        all_lessons = list(lesson.course.lessons.all())
        try:
            current_idx = all_lessons.index(lesson)
            if progress.is_completed and current_idx + 1 < len(all_lessons):
                return redirect('lesson_detail', lesson_id=all_lessons[current_idx + 1].id)
        except ValueError:
            pass
        return redirect('lesson_detail', lesson_id=lesson.id)
    return redirect('course_list')
