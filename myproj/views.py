from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone
from .models import User, Note, Task
from .forms import RegisterForm, LoginForm, NoteForm, TaskForm


def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            password = form.cleaned_data.get('password')
            confirm_password = form.cleaned_data.get('confirm_password')

            if password == confirm_password:
                user = form.save()
                messages.success(request, 'Регистрация прошла успешно')
                return redirect('login')
            else:
                messages.error(request, 'Пароли не совпадают')
    else:
        form = RegisterForm()
    return render(request, 'myproj/register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            name = form.cleaned_data.get('name')
            password = form.cleaned_data.get('password')

            try:
                user = User.objects.get(name=name, password=password)
                request.session['user_id'] = user.id
                request.session['user_name'] = user.name
                messages.success(request, f'Добро пожаловать, {user.name}!')
                return redirect('home')
            except User.DoesNotExist:
                messages.error(request, 'Неверное имя пользователя или пароль')
    else:
        form = LoginForm()
    return render(request, 'myproj/login.html', {'form': form})


def guest_login(request):
    """Вход как гость без регистрации"""
    # Проверяем, существует ли гость в базе
    try:
        guest = User.objects.get(name='guest')
    except User.DoesNotExist:
        # Если гостя нет, создаем его автоматически
        guest = User.objects.create(
            name='guest',
            email='guest@example.com',
            department='Гость',
            password=''  # пароль не нужен для гостя
        )

    # Устанавливаем сессию для гостя
    request.session['user_id'] = guest.id
    request.session['user_name'] = 'Гость'
    messages.info(request, 'Вы вошли как гость. Для сохранения данных зарегистрируйтесь!')
    return redirect('home')


def logout_view(request):
    if 'user_id' in request.session:
        del request.session['user_id']
        del request.session['user_name']
    messages.success(request, 'Вы вышли из системы')
    return redirect('login')


def get_current_user(request):
    user_id = request.session.get('user_id')
    if user_id:
        try:
            return User.objects.get(id=user_id)
        except User.DoesNotExist:
            return None
    return None


def home(request):
    user = get_current_user(request)
    if not user:
        return redirect('login')

    recent_notes = Note.objects.filter(user=user).order_by('-created_at')[:5]
    active_tasks = Task.objects.filter(user=user, status='pending').order_by('deadline')[:5]

    return render(request, 'myproj/home.html', {
        'user': user,
        'recent_notes': recent_notes,
        'active_tasks': active_tasks,
    })


def note_list(request):
    user = get_current_user(request)
    if not user:
        return redirect('login')

    notes = Note.objects.filter(user=user).order_by('-created_at')
    return render(request, 'myproj/note_list.html', {'notes': notes, 'user': user})


def note_create(request):
    user = get_current_user(request)
    if not user:
        return redirect('login')

    if request.method == 'POST':
        form = NoteForm(request.POST)
        if form.is_valid():
            note = form.save(commit=False)
            note.user = user
            note.created_at = timezone.now()
            note.save()
            messages.success(request, 'Заметка создана')
            return redirect('note_list')
    else:
        form = NoteForm()
    return render(request, 'myproj/note_form.html', {'form': form, 'user': user})


def note_delete(request, pk):
    user = get_current_user(request)
    if not user:
        return redirect('login')

    note = get_object_or_404(Note, pk=pk, user=user)
    if request.method == 'POST':
        note.delete()
        messages.success(request, 'Заметка удалена')
        return redirect('note_list')
    return render(request, 'myproj/note_confirm_delete.html', {'note': note, 'user': user})


def task_list(request):
    user = get_current_user(request)
    if not user:
        return redirect('login')

    tasks = Task.objects.filter(user=user).order_by('deadline')
    return render(request, 'myproj/task_list.html', {'tasks': tasks, 'user': user})


def task_create(request):
    user = get_current_user(request)
    if not user:
        return redirect('login')

    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = user
            task.save()
            messages.success(request, 'Задача создана')
            return redirect('task_list')
    else:
        form = TaskForm()
    return render(request, 'myproj/task_form.html', {'form': form, 'user': user})


def task_complete(request, pk):
    user = get_current_user(request)
    if not user:
        return redirect('login')

    task = get_object_or_404(Task, pk=pk, user=user)
    task.status = 'completed'
    task.save()
    messages.success(request, 'Задача выполнена')
    return redirect('task_list')
