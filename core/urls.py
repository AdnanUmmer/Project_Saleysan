from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("how-it-works/", views.how_it_works, name="how_it_works"),
    path("solutions/", views.solutions, name="solutions"),
    path("roadmap/", views.roadmap, name="roadmap"),
    path("faq/", views.faq, name="faq"),
    path("news/", views.news, name="news"),
    path("news/category/<slug:slug>/", views.news, name="news_category"),
    path("news/<slug:slug>/", views.news_detail, name="news_detail"),
    path("contact/", views.contact, name="contact"),
    path("subscribe/", views.subscribe, name="subscribe"),
    path("p/<slug:slug>/", views.custom_page, name="custom_page"),
]
