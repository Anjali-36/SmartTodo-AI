from django.urls import path, include
from Todolist import views

urlpatterns = [
    path("", views.homepage, name="Homepage"),
    path("todolist/", views.todolist, name="Todolist"),
    path("todolist/delete_task/<task_id>", views.delete_task, name="delete_task"),
    path("todolist/edit_task/<task_id>", views.edit_task, name="edit_task"),
    path("todolist/complete/<task_id>", views.complete_task, name="complete_task"),
    path("todolist/pending/<task_id>", views.pending_task, name="pending_task"),
    path("contact/", views.contact, name="Contact"),
    path("about/", views.about, name="About"),
]
