import re
from django.shortcuts import render, redirect
from django.contrib import messages
from django.utils import timezone
from django.http import HttpRequest, HttpResponse
from django.db import connection
from .forms import UserCreateForm, LoginForm
from .models import SCUsername, ScModlvl02
from .models import ScModlvl01
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
import json
from .models import ScModlvl01, ScModlvl02, ScModlvl03


# Helper: DB function ko call kare
def db_authenticate(username, password):
    with connection.cursor() as cursor:
        cursor.execute("SELECT check_login(%s, %s);", [username, password])
        result = cursor.fetchone()
    return result[0] if result else False


def signup_view(request: HttpRequest) -> HttpResponse:
    if request.method == 'POST':
        form = UserCreateForm(request.POST)
        if form.is_valid():
            # plain password DB me save karna
            user = SCUsername.create_user(
                descr=form.cleaned_data['descr'],
                dept=form.cleaned_data['dept'],
                raw_password=form.cleaned_data['password'],  # plain text
                compc='DEFAULT',
            )
            messages.success(request, f"User {user.descr} created successfully!")
            return redirect('login')
    else:
        form = UserCreateForm()
    return render(request, 'accounts/signup.html', {'form': form})


def login_view(request: HttpRequest) -> HttpResponse:
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            uname = form.cleaned_data['username']
            pwd = form.cleaned_data['password']

            # function call instead of raw query
            usrid = db_authenticate(uname, pwd)

            if usrid:
                request.session['auth_usrid'] = usrid  # global session value
                request.session['login_time'] = timezone.now().isoformat()
                messages.success(request, "Login successful.")
                return redirect('home')
            else:
                messages.error(request, "Invalid username or password.")
    else:
        form = LoginForm()
    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request: HttpRequest) -> HttpResponse:
    request.session.flush()
    messages.info(request, "Logged out.")
    return redirect('login')


def login_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.session.get('auth_usrid'):
            messages.error(request, "Please login first.")
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return wrapper


@login_required
def home_view(request: HttpRequest) -> HttpResponse:
    uid = request.session.get('auth_usrid')
    user = SCUsername.objects.filter(usrid=uid).first()
    users = SCUsername.objects.all().values("descr", "dept", "paswd")
    return render(request, 'accounts/home.html', {
        "user": user,
        "users": users
    })



# sc model 00  user table


from .models import ScModlvl01

@login_required
def module_view(request):
    modules = ScModlvl01.objects.all()
    return render(request, 'accounts/module.html', {"modules": modules})


# modules se api bana kr data lana or dena 

# views.py
@csrf_exempt
def update_module(request):
    if request.method == "POST":
        data = json.loads(request.body.decode("utf-8"))
        try:
            descr = (data.get("descr") or "").strip()
            if not descr:
                return JsonResponse({"success": False, "error": "Module name required"})

            mcode = data.get("mcode") or ScModlvl01.next_mcode()
            obj, created = ScModlvl01.objects.update_or_create(
                mcode=mcode,
                defaults={
                    "descr": descr,
                    "dfdir": "",                 # DB me NOT NULL hai to blank rakho
                    "stats": data.get("stats", "E"),
                    "entdt": timezone.now(),
                }
            )
            return JsonResponse({"success": True, "created": created, "mcode": obj.mcode})
        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)})
    return JsonResponse({"success": False, "error": "Invalid request"})

# website page
def website_page(request):
    return render(request, 'accounts/website_page.html')

# sc model 02  user table



@login_required
def submodule_view(request):
    rows = ScModlvl02.objects.all().order_by('ordby', 'scode')
    return render(request, 'accounts/submodule.html', {"rows": rows})

@csrf_exempt
def update_submodule(request):
    if request.method == "POST":
        data = json.loads(request.body.decode("utf-8"))
        try:
            descr = (data.get("descr") or "").strip()
            if not descr:
                return JsonResponse({"success": False, "error": "Module name required"})

            scode = data.get("scode") or ScModlvl02.next_scode()
            obj, created = ScModlvl02.objects.update_or_create(
                scode=scode,
                defaults={
                    "descr": descr,
                    "stats": data.get("stats", "E"),
                    "ent_dt": timezone.now(),
                    # ordby optional; bhejna ho to UI se pass kar sakte ho
                }
            )
            return JsonResponse({"success": True, "created": created, "scode": obj.scode})
        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)})
    return JsonResponse({"success": False, "error": "Invalid request"})


    # scmodel 03  user table

# accounts/views.py

@login_required
def modlvl03_view(request):
    # sirf yahi 5 columns bhejo
    rows = list(
        ScModlvl03.objects.order_by('tcode')
        .values('tcode', 'descr', 'mcode', 'scode', 'stats')
    )

    mopts = list(ScModlvl01.objects.values('mcode', 'descr'))
    sopts = list(ScModlvl02.objects.values('scode', 'descr'))
    import json as _json
    return render(request, 'accounts/modlvl03.html', {
        "rows": rows,
        "mopts_json": _json.dumps(mopts),
        "sopts_json": _json.dumps(sopts),
    })


@csrf_exempt
def update_modlvl03(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "error": "Invalid request"})
    data = json.loads(request.body.decode("utf-8"))
    try:
        descr = (data.get("descr") or "").strip()
        mcode = (data.get("mcode") or "").strip()
        scode = (data.get("scode") or "").strip()
        stats = (data.get("stats") or "E").strip() or "E"

        if not descr: return JsonResponse({"success": False, "error": "Description required"})
        if not mcode: return JsonResponse({"success": False, "error": "Parent Module required"})
        if not scode: return JsonResponse({"success": False, "error": "Sub Module required"})

        tcode = (data.get("tcode") or "").strip() or ScModlvl03.next_tcode()

        obj, created = ScModlvl03.objects.update_or_create(
            tcode=tcode,
            defaults={"descr": descr, "mcode": mcode, "scode": scode, "stats": stats}
        )
        return JsonResponse({"success": True, "created": created, "tcode": obj.tcode})
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)})
