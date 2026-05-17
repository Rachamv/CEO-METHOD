from django.shortcuts import render, redirect
from django.contrib.auth import login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from .forms import UserUpdateForm, ProfileUpdateForm, EmailRegistrationForm
from .models import Profile
from django.contrib import messages

# from .models import Profile
def home(request):
    if request.user.is_authenticated:
        active_challenge = None
        recent_posts = []
        try:
            from challenges.models import TradingAccount
            active_challenge = TradingAccount.objects.filter(user=request.user, status__in=['Active', 'Phase 2']).first()
        except Exception:
            pass
            
        try:
            from blog.models import Post
            recent_posts = Post.objects.filter(status=1).order_by('-created_on')[:3]
        except Exception:
            pass
            
        context = {
            'active_challenge': active_challenge,
            'recent_posts': recent_posts
        }
        return render(request, 'dashboard/index.html', context)
    else:
        return render(request, 'pages/landing.html')

def logout_view(request):
    auth_logout(request)
    return redirect('home')

def register_view(request):
    ref_code = request.GET.get('ref') or request.POST.get('ref')
    if request.method == 'POST':
        form = EmailRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            if ref_code:
                try:
                    referer_profile = Profile.objects.get(referral_code=ref_code)
                    user.profile.referred_by = referer_profile.user
                    user.profile.save()
                except Profile.DoesNotExist:
                    pass
            login(request, user, backend='users.backends.EmailBackend')
            return redirect('home')
    else:
        form = EmailRegistrationForm()
    return render(request, 'registration/register.html', {'form': form, 'ref': ref_code})

@login_required
def profile(request):
    if request.method == 'POST':
        u_form = UserUpdateForm(request.POST, instance=request.user)
        p_form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user.profile)
        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()
            messages.success(request, 'Your profile has been updated!')
            return redirect('profile')
    else:
        u_form = UserUpdateForm(instance=request.user)
        p_form = ProfileUpdateForm(instance=request.user.profile)

    try:
        from challenges.models import TradingAccount
        trading_accounts = TradingAccount.objects.filter(user=request.user)
    except Exception:
        trading_accounts = []

    context = {
        'u_form': u_form,
        'p_form': p_form,
        'trading_accounts': trading_accounts
    }
    return render(request, 'users/profile.html', context)

@login_required
def request_account_deletion(request):
    if request.method == 'POST':
        request.user.profile.deletion_requested = True
        request.user.profile.save()
        messages.success(request, 'Your request to delete your account has been sent to the administrator.')
        return redirect('profile')
    return redirect('home')


import stripe
from django.conf import settings
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt

stripe.api_key = settings.STRIPE_SECRET_KEY

@login_required
def upgrade_view(request):
    return render(request, 'users/upgrade.html')

@login_required
def create_checkout_session(request):
    domain_url = 'http://127.0.0.1:8000/'
    try:
        checkout_session = stripe.checkout.Session.create(
            client_reference_id=request.user.id if request.user.is_authenticated else None,
            success_url=domain_url + 'profile/?success=true',
            cancel_url=domain_url + 'upgrade/?canceled=true',
            payment_method_types=['card'],
            mode='subscription', 
            line_items=[
                {
                    'price': settings.STRIPE_PRO_PRICE_ID,
                    'quantity': 1,
                }
            ]
        )
        return redirect(checkout_session.url, code=303)
    except Exception as e:
        return JsonResponse({'error': str(e)})

@csrf_exempt
def stripe_webhook(request):
    payload = request.body
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')
    event = None

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
        )
    except ValueError as e:
        return HttpResponse(status=400)
    except stripe.error.SignatureVerificationError as e:
        return HttpResponse(status=400)

    if event['type'] == 'checkout.session.completed':
        session = event['data']['object']
        client_reference_id = session.get('client_reference_id')
        if client_reference_id:
            from django.contrib.auth.models import User
            try:
                user = User.objects.get(id=client_reference_id)
                user.profile.is_pro = True
                user.profile.save()
            except User.DoesNotExist:
                pass

    return HttpResponse(status=200)
