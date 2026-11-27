from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse, reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from .forms import TaskForm
from .models import Task


class TaskListView(LoginRequiredMixin, ListView):
    model = Task
    template_name = 'tasks/task_list.html'
    context_object_name = 'tasks'
    paginate_by = 5

    def get_queryset(self):
        queryset = Task.objects.filter(owner=self.request.user)
        status = self.request.GET.get('status', '')
        valid_statuses = Task.Status.values

        self.current_status = status if status in valid_statuses else ''

        if self.current_status:
            queryset = queryset.filter(status=self.current_status)

        return queryset.order_by('-created_at', '-id')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        context['current_status'] = getattr(self, 'current_status', '')

        return context


class OwnedTaskMixin(LoginRequiredMixin):
    model = Task

    def get_queryset(self):
        return Task.objects.filter(owner=self.request.user)


class TaskDetailView(OwnedTaskMixin, DetailView):
    template_name = 'tasks/task_detail.html'
    context_object_name = 'task'


class TaskCreateView(LoginRequiredMixin, CreateView):
    model = Task
    form_class = TaskForm
    template_name = 'tasks/task_form.html'
    success_url = reverse_lazy('tasks:list')

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


class TaskUpdateView(OwnedTaskMixin, UpdateView):
    form_class = TaskForm
    template_name = 'tasks/task_form.html'

    def get_success_url(self):
        return reverse('tasks:detail', kwargs={'pk': self.object.pk})


class TaskDeleteView(OwnedTaskMixin, DeleteView):
    template_name = 'tasks/task_confirm_delete.html'
    success_url = reverse_lazy('tasks:list')
