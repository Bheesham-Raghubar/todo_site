from django.test import TestCase
from django.urls import reverse

from .models import Todo


class TodoModelTests(TestCase):
    def test_str_returns_title(self):
        self.assertEqual(str(Todo(title="Buy milk")), "Buy milk")

    def test_defaults_and_created_at(self):
        todo = Todo.objects.create(title="A")
        self.assertFalse(todo.completed)
        self.assertEqual(todo.description, "")
        self.assertIsNotNone(todo.created_at)

    def test_default_ordering_open_tasks_first(self):
        done = Todo.objects.create(title="done", completed=True)
        open_ = Todo.objects.create(title="open")
        self.assertEqual(list(Todo.objects.all()), [open_, done])


class ReadTests(TestCase):
    def test_empty_list_message(self):
        response = self.client.get(reverse("tasks:list"))
        self.assertContains(response, "There are no tasks yet.")

    def test_list_and_detail(self):
        todo = Todo.objects.create(title="Read me", description="Body text")
        self.assertContains(self.client.get(reverse("tasks:list")), "Read me")
        detail = self.client.get(reverse("tasks:detail", args=[todo.pk]))
        self.assertContains(detail, "Body text")

    def test_missing_task_returns_404(self):
        for name in ("detail", "update", "delete"):
            response = self.client.get(reverse(f"tasks:{name}", args=[9999]))
            self.assertEqual(response.status_code, 404, name)


class CreateTests(TestCase):
    def test_get_shows_empty_form_with_csrf(self):
        response = self.client.get(reverse("tasks:create"))
        self.assertContains(response, "csrfmiddlewaretoken")
        self.assertContains(response, "Cancel")

    def test_valid_post_creates_and_redirects(self):
        response = self.client.post(reverse("tasks:create"), {"title": "New one"})
        self.assertRedirects(response, reverse("tasks:list"))
        self.assertEqual(Todo.objects.count(), 1)  # no description needed

    def test_blank_and_whitespace_titles_rejected(self):
        for bad in ("", "     "):
            response = self.client.post(reverse("tasks:create"), {"title": bad})
            self.assertEqual(response.status_code, 200)
            self.assertTrue(response.context["form"].errors["title"])
        self.assertEqual(Todo.objects.count(), 0)

    def test_title_over_150_chars_rejected_and_input_kept(self):
        long_title = "x" * 151
        response = self.client.post(
            reverse("tasks:create"), {"title": long_title, "description": "keep me"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "keep me")
        self.assertEqual(Todo.objects.count(), 0)

    def test_created_at_cannot_be_posted(self):
        self.client.post(
            reverse("tasks:create"),
            {"title": "T", "created_at": "2001-01-01 00:00:00"},
        )
        self.assertGreater(Todo.objects.get().created_at.year, 2001)


class UpdateTests(TestCase):
    def setUp(self):
        self.todo = Todo.objects.create(title="Old", description="old desc")

    def test_get_prepopulates(self):
        response = self.client.get(reverse("tasks:update", args=[self.todo.pk]))
        self.assertContains(response, 'value="Old"')

    def test_update_keeps_pk_and_does_not_duplicate(self):
        url = reverse("tasks:update", args=[self.todo.pk])
        response = self.client.post(url, {"title": "New", "description": "new desc"})
        self.assertRedirects(response, reverse("tasks:detail", args=[self.todo.pk]))
        self.assertEqual(Todo.objects.count(), 1)
        self.todo.refresh_from_db()
        self.assertEqual(self.todo.title, "New")

    def test_completed_can_be_set_and_cleared_in_form(self):
        url = reverse("tasks:update", args=[self.todo.pk])
        self.client.post(url, {"title": "Old", "completed": "on"})
        self.todo.refresh_from_db()
        self.assertTrue(self.todo.completed)
        self.client.post(url, {"title": "Old"})
        self.todo.refresh_from_db()
        self.assertFalse(self.todo.completed)

    def test_invalid_update_redisplays(self):
        url = reverse("tasks:update", args=[self.todo.pk])
        response = self.client.post(url, {"title": "  "})
        self.assertEqual(response.status_code, 200)
        self.todo.refresh_from_db()
        self.assertEqual(self.todo.title, "Old")

    def test_toggle_requires_post_and_flips(self):
        url = reverse("tasks:toggle", args=[self.todo.pk])
        self.assertEqual(self.client.get(url).status_code, 405)
        self.client.post(url)
        self.todo.refresh_from_db()
        self.assertTrue(self.todo.completed)


class DeleteTests(TestCase):
    def setUp(self):
        self.keep = Todo.objects.create(title="Keep")
        self.gone = Todo.objects.create(title="Gone")

    def test_get_only_confirms(self):
        response = self.client.get(reverse("tasks:delete", args=[self.gone.pk]))
        self.assertContains(response, "Gone")
        self.assertContains(response, "csrfmiddlewaretoken")
        self.assertEqual(Todo.objects.count(), 2)

    def test_post_deletes_only_selected_then_detail_404(self):
        response = self.client.post(reverse("tasks:delete", args=[self.gone.pk]))
        self.assertRedirects(response, reverse("tasks:list"))
        self.assertEqual(list(Todo.objects.all()), [self.keep])
        detail = self.client.get(reverse("tasks:detail", args=[self.gone.pk]))
        self.assertEqual(detail.status_code, 404)
