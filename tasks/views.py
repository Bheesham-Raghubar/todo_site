from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import TodoForm
from .models import Todo


def todo_list(request):
    todos = Todo.objects.all()  # ordering comes from Todo.Meta.ordering
    return render(request, "tasks/todo_list.html", {"todos": todos})


def todo_detail(request, pk):
    todo = get_object_or_404(Todo, pk=pk)
    return render(request, "tasks/todo_detail.html", {"todo": todo})


def todo_create(request):
    if request.method == "POST":
        form = TodoForm(request.POST)
        if form.is_valid():
            todo = form.save()
            messages.success(request, f"Added “{todo.title}”.")
            return redirect("tasks:list")
    else:
        form = TodoForm()
    return render(
        request,
        "tasks/todo_form.html",
        {
            "form": form,
            "heading": "New task",
        },
    )


def todo_update(request, pk):
    todo = get_object_or_404(Todo, pk=pk)
    if request.method == "POST":
        form = TodoForm(request.POST, instance=todo)  # same instance: UPDATE, not INSERT
        if form.is_valid():
            form.save()
            messages.success(request, f"Saved changes to “{todo.title}”.")
            return redirect("tasks:detail", pk=todo.pk)
    else:
        form = TodoForm(instance=todo)
    return render(
        request,
        "tasks/todo_form.html",
        {
            "form": form,
            "todo": todo,
            "heading": "Edit task",
        },
    )


def todo_delete(request, pk):
    todo = get_object_or_404(Todo, pk=pk)
    if request.method == "POST":
        title = todo.title
        todo.delete()
        messages.success(request, f"Deleted “{title}”.")
        return redirect("tasks:list")
    # GET only shows the confirmation page.
    return render(request, "tasks/todo_confirm_delete.html", {"todo": todo})


@require_POST
def todo_toggle(request, pk):
    todo = get_object_or_404(Todo, pk=pk)
    todo.completed = not todo.completed
    todo.save(update_fields=["completed"])
    state = "complete" if todo.completed else "not complete"
    messages.success(request, f"Marked “{todo.title}” as {state}.")
    next_url = request.POST.get("next")
    if next_url == "detail":
        return redirect("tasks:detail", pk=todo.pk)
    return redirect("tasks:list")
