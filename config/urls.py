"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from accounts.views import modlvl03_view, module_view, signup_view, login_view, logout_view, home_view, submodule_view, update_modlvl03, update_module, update_submodule, website_page

urlpatterns = [
    path('admin/', admin.site.urls),
    path('login/', login_view, name='login'),
    path('signup/', signup_view, name='signup'),
    path('home/', home_view, name='home'),
    path('logout/', logout_view, name='logout'),
    path('modules/', module_view, name='modules'),
    path('modules/update/', update_module, name='update_module'),
    path('',website_page,name='website_page'), 
    path('submodules/', submodule_view, name='submodules'),
    path('submodules/update/', update_submodule, name='update_submodule'),
    path('modlvl03/', modlvl03_view, name='modlvl03'),
    path('modlvl03/update/', update_modlvl03, name='update_modlvl03'),

]
