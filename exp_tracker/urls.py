from django.urls import path,include
from . import views

urlpatterns = [
    path('',views.home,name='home'),
    path('expenses',views.ExpenseListView.as_view(), name='expenses'),
    path('accounts/logout/', views.custom_logout, name='logout'),
    path('accounts/login/',views.login_view, name='login' ),
    path('accounts/',include('django.contrib.auth.urls')),
]
