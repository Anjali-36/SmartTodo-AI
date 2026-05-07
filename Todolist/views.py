from django.shortcuts import render, redirect, get_object_or_404
from Todolist.models import Task
from Todolist.forms import TaskForm
from django.contrib import messages
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.db.models import F, Case, When, IntegerField, Value


# 🏠 Homepage
def homepage(request):
    return render(request, "main.html")


# 📋 TASK LIST
@login_required
def todolist(request):

    today = timezone.now().date()

    # ➕ FORM
    form = TaskForm(request.POST or None)

    # 🎤 VOICE INPUT
    voice_task = request.GET.get("voice_task")
    voice_due_date = request.GET.get("due_date")
    voice_priority = request.GET.get("priority")

    # ✔ SAFE VOICE ADD (ONLY WHEN INTENT IS CLEAR)
    is_voice_mode = voice_task and not any([
        request.GET.get('q'),
        request.GET.get('filter'),
        request.GET.get('sort'),
        request.GET.get('page'),
    ])

    if is_voice_mode:
        Task.objects.create(
            owner=request.user,
            task=voice_task,
            due_date=voice_due_date if voice_due_date else None,
            priority=voice_priority if voice_priority else "Low"
        )
        messages.success(request, "Voice task added successfully!")
        return redirect('Todolist')

    # ➕ NORMAL TASK ADD
    if request.method == 'POST':
        if form.is_valid():
            task = form.save(commit=False)
            task.owner = request.user
            task.save()
            messages.success(request, "Task added successfully!")
            return redirect('Todolist')
        else:
            messages.error(request, "Please correct the form errors.")

    # 📊 TASK QUERY
    tasks = Task.objects.filter(owner=request.user)

    # 🔍 SEARCH
    query = request.GET.get('q', '')
    if query:
        tasks = tasks.filter(task__icontains=query)

    # 🎯 FILTER
    filter_status = request.GET.get('filter', 'all')

    if filter_status == 'completed':
        tasks = tasks.filter(is_completed=True)

    elif filter_status == 'pending':
        tasks = tasks.filter(is_completed=False)

    elif filter_status == 'overdue':
        tasks = tasks.filter(due_date__lt=today, is_completed=False)

    elif filter_status == 'high_pending':
        tasks = tasks.filter(priority="High", is_completed=False)

    # 🎯 SORT
    sort = request.GET.get('sort', '')

    if sort == 'due':
        tasks = tasks.order_by(F('due_date').asc(nulls_last=True))

    elif sort == 'priority':
        tasks = tasks.annotate(
            priority_order=Case(
                When(priority='High', then=1),
                When(priority='Medium', then=2),
                When(priority='Low', then=3),
                output_field=IntegerField(),
            )
        ).order_by('priority_order', F('due_date').asc(nulls_last=True))

    elif sort == 'latest':
        tasks = tasks.order_by('-id')

    else:
        tasks = tasks.annotate(
            overdue_order=Case(
                When(due_date__lt=today, is_completed=False, then=Value(1)),
                default=Value(0),
                output_field=IntegerField(),
            )
        ).order_by('-overdue_order', F('due_date').asc(nulls_last=True), '-id')

    # 📄 PAGINATION
    paginator = Paginator(tasks, 8)
    page = request.GET.get('page', 1)
    all_tasks = paginator.get_page(page)

    return render(request, "todolist.html", {
        'form': form,
        'all_tasks': all_tasks,
        'query': query,
        'filter_status': filter_status,
        'today': today,
        'sort': sort,
    })

# ❌ DELETE TASK
@login_required
def delete_task(request, task_id):
    task = get_object_or_404(Task, id=task_id, owner=request.user)
    task.delete()

    messages.success(request, "Task deleted successfully!")
    return redirect('Todolist')


# ✏️ EDIT TASK
@login_required
def edit_task(request, task_id):
    task = get_object_or_404(Task, id=task_id, owner=request.user)

    form = TaskForm(request.POST or None, instance=task)

    if request.method == "POST":
        if form.is_valid():
            form.save()
            messages.success(request, "Task updated successfully!")
            return redirect('Todolist')
        else:
            messages.error(request, "Please correct the errors.")

    return render(request, "edit.html", {
        "form": form,
        "task_obj": task
    })


# ✅ COMPLETE TASK
@login_required
def complete_task(request, task_id):
    task = get_object_or_404(Task, id=task_id, owner=request.user)
    task.is_completed = True
    task.save()

    messages.success(request, "Task marked as completed!")
    return redirect('Todolist')


# 🔄 MARK PENDING
@login_required
def pending_task(request, task_id):
    task = get_object_or_404(Task, id=task_id, owner=request.user)
    task.is_completed = False
    task.save()

    messages.success(request, "Task marked as pending!")
    return redirect('Todolist')


# 📞 CONTACT
def contact(request):
    return render(request, "contact.html")


# ℹ️ ABOUT
def about(request):
    return render(request, "about.html")