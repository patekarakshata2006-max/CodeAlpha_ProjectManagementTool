

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from django.db.models import Q, Count
from django.utils import timezone
from django.http import JsonResponse, HttpResponseForbidden
from django.views.decorators.http import require_POST
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

from .models import Project, ProjectMember, Task, Comment, Notification
from .forms import RegisterForm, ProjectForm, TaskForm, CommentForm


def send_live_event(group_name, event_type, data):
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        group_name,
        {
            'type': 'live_event',
            'event_type': event_type,
            'data': data,
        }
    )


def create_notification(recipient, actor, message, project=None, task=None):
    if recipient == actor:
        return

    notification = Notification.objects.create(
        recipient=recipient,
        actor=actor,
        project=project,
        task=task,
        message=message,
    )

    send_live_event(
        f'user_{recipient.id}',
        'notification',
        {
            'id': notification.id,
            'message': notification.message,
            'created_at': timezone.localtime(
                notification.created_at
            ).strftime('%d %b, %I:%M %p'),
            'url': (
                f'/projects/{project.id}/'
                if project else '/notifications/'
            ),
        }
    )


def broadcast_project_event(project, event_type, data):
    send_live_event(f'project_{project.id}', event_type, data)


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Your TaskFlow account is ready.')
            return redirect('dashboard')
    else:
        form = RegisterForm()

    return render(request, 'core/register.html', {'form': form})


@login_required
def dashboard(request):
    projects = Project.objects.filter(
        members=request.user
    ).annotate(
        task_count=Count('tasks', distinct=True)
    ).distinct().order_by('-created_at')

    tasks = Task.objects.filter(
        project__members=request.user
    ).select_related('project', 'assigned_to')

    context = {
        'projects': projects,
        'total_projects': projects.count(),
        'total_tasks': tasks.count(),
        'completed_tasks': tasks.filter(status='completed').count(),
        'pending_tasks': tasks.exclude(status='completed').count(),
        'recent_tasks': tasks.order_by('-created_at')[:5],
        'unread_count': Notification.objects.filter(
            recipient=request.user, is_read=False
        ).count(),
    }

    return render(request, 'core/dashboard.html', context)


@login_required
def create_project(request):
    if request.method == 'POST':
        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.owner = request.user
            project.save()

            ProjectMember.objects.get_or_create(
                project=project,
                user=request.user
            )

            messages.success(request, 'Project created successfully.')
            return redirect('project_detail', project_id=project.id)
    else:
        form = ProjectForm()

    return render(request, 'core/project_form.html', {'form': form})


@login_required
def project_detail(request, project_id):
    project = get_object_or_404(
        Project.objects.filter(members=request.user).distinct(),
        id=project_id
    )

    tasks = project.tasks.select_related(
        'assigned_to', 'created_by'
    ).prefetch_related('comments__user')

    task_form = TaskForm(project=project)
    comment_form = CommentForm()

    context = {
        'project': project,
        'tasks': tasks,
        'todo_tasks': tasks.filter(status='todo'),
        'progress_tasks': tasks.filter(status='in_progress'),
        'completed_tasks': tasks.filter(status='completed'),
        'task_form': task_form,
        'comment_form': comment_form,
        'members': project.members.all(),
        'is_owner': project.owner == request.user,
        'unread_count': Notification.objects.filter(
            recipient=request.user, is_read=False
        ).count(),
    }

    return render(request, 'core/project_detail.html', context)


@login_required
def add_member(request, project_id):
    project = get_object_or_404(Project, id=project_id)

    if project.owner != request.user:
        return HttpResponseForbidden('Only the project owner can add members.')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()

        try:
            member = User.objects.get(username=username)
            if ProjectMember.objects.filter(
                project=project, user=member
            ).exists():
                messages.info(request, 'This user is already a member.')
            else:
                ProjectMember.objects.create(
                    project=project, user=member
                )
                create_notification(
                    member,
                    request.user,
                    f'You were added to the project "{project.name}".',
                    project=project
                )
                messages.success(request, f'{username} added to the project.')
        except User.DoesNotExist:
            messages.error(request, 'No user found with that username.')

    return redirect('project_detail', project_id=project.id)


@login_required
def create_task(request, project_id):
    project = get_object_or_404(
        Project.objects.filter(members=request.user).distinct(),
        id=project_id
    )

    if request.method == 'POST':
        form = TaskForm(request.POST, project=project)
        if form.is_valid():
            task = form.save(commit=False)
            task.project = project
            task.created_by = request.user
            task.save()

            if task.assigned_to:
                create_notification(
                    task.assigned_to,
                    request.user,
                    f'You were assigned a task: "{task.title}".',
                    project=project,
                    task=task
                )

            broadcast_project_event(
                project,
                'task_created',
                {
                    'task_id': task.id,
                    'title': task.title,
                    'status': task.status,
                }
            )
            messages.success(request, 'Task created successfully.')

    return redirect('project_detail', project_id=project.id)


@login_required
def update_task_status(request, task_id):
    task = get_object_or_404(
        Task.objects.filter(project__members=request.user).distinct(),
        id=task_id
    )

    if request.method == 'POST':
        new_status = request.POST.get('status')
        valid_statuses = ['todo', 'in_progress', 'completed']

        if new_status in valid_statuses:
            task.status = new_status
            task.save(update_fields=['status'])

            broadcast_project_event(
                task.project,
                'task_updated',
                {
                    'task_id': task.id,
                    'status': task.status,
                }
            )
            messages.success(request, 'Task status updated.')

    return redirect('project_detail', project_id=task.project.id)


@login_required
def add_comment(request, task_id):
    task = get_object_or_404(
        Task.objects.filter(project__members=request.user).distinct(),
        id=task_id
    )

    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.task = task
            comment.user = request.user
            comment.save()

            recipients = set()
            recipients.add(task.created_by)
            if task.assigned_to:
                recipients.add(task.assigned_to)

            for recipient in recipients:
                create_notification(
                    recipient,
                    request.user,
                    f'{request.user.username} commented on "{task.title}".',
                    project=task.project,
                    task=task
                )

            broadcast_project_event(
                task.project,
                'comment_added',
                {
                    'task_id': task.id,
                    'username': request.user.username,
                }
            )

            messages.success(request, 'Comment added.')

    return redirect('project_detail', project_id=task.project.id)


@login_required
def notifications_view(request):
    notifications = Notification.objects.filter(
        recipient=request.user
    ).select_related('actor', 'project', 'task')

    return render(
        request,
        'core/notifications.html',
        {
            'notifications': notifications,
            'unread_count': notifications.filter(is_read=False).count(),
        }
    )


@login_required
@require_POST
def mark_notification_read(request, notification_id):
    notification = get_object_or_404(
        Notification,
        id=notification_id,
        recipient=request.user
    )
    notification.is_read = True
    notification.save(update_fields=['is_read'])

    return JsonResponse({'success': True})


@login_required
@require_POST
def mark_all_notifications_read(request):
    Notification.objects.filter(
        recipient=request.user,
        is_read=False
    ).update(is_read=True)

    return JsonResponse({'success': True})

