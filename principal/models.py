import uuid
from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class Profile(models.Model):
    ROLE_CHOICES = (
        ('student', 'Estudiante'),
        ('admin', 'Administrador'),
    )
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    age = models.IntegerField(null=True, blank=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='student')
    xp = models.IntegerField(default=0)
    chapters_read_count = models.IntegerField(default=0)  # Mantenido para registrar número de elementos vistos
    avatar_color = models.CharField(max_length=20, default='blue')
    coins = models.IntegerField(default=0)  # Economía de monedas del usuario
    auth_key = models.CharField(max_length=64, unique=True, null=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.auth_key:
            self.auth_key = uuid.uuid4().hex
        super().save(*args, **kwargs)

    @property
    def rank_title(self):
        # Obtener los cursos completados del usuario
        completed_courses_count = UserCourseProgress.objects.filter(user=self.user, exam_passed=True).count()
        if completed_courses_count == 0:
            return "Recluta de Seguridad"
        elif completed_courses_count == 1:
            return "Especialista en Ciberdefensa"
        elif completed_courses_count == 2:
            return "Guardián de la Fortaleza"
        else:
            return "CISO de la Fortaleza"

    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"

class Course(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    icon = models.CharField(max_length=50, default='🛡️')

    def __str__(self):
        return self.title

class Session(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='sessions')
    title = models.CharField(max_length=200)
    order = models.IntegerField(default=1)
    file_upload = models.FileField(upload_to='session_files/', blank=True, null=True)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.course.title} - {self.title}"

class ContentItem(models.Model):
    ITEM_TYPES = (
        ('video', 'Video'),
        ('presentation', 'Presentación'),
        ('board_written', 'Escrito de Tablero'),
        ('image', 'Imagen'),
        ('quiz', 'Prueba Interactiva'),
    )
    QUESTION_TYPES = (
        ('choice', 'Selección Simple'),
        ('text', 'Respuesta Escrita'),
    )
    session = models.ForeignKey(Session, on_delete=models.CASCADE, related_name='items')
    title = models.CharField(max_length=200)
    item_type = models.CharField(max_length=20, choices=ITEM_TYPES)
    content_text = models.TextField(blank=True, null=True)  # Para presentaciones o escritos
    media_url = models.CharField(max_length=500, blank=True, null=True)  # Para videos/imágenes
    order = models.IntegerField(default=1)

    # Campos específicos de pruebas interactivas (Quizzes)
    question_type = models.CharField(max_length=20, choices=QUESTION_TYPES, default='choice', blank=True, null=True)
    option_a = models.CharField(max_length=200, blank=True, null=True)
    option_b = models.CharField(max_length=200, blank=True, null=True)
    option_c = models.CharField(max_length=200, blank=True, null=True)
    option_d = models.CharField(max_length=200, blank=True, null=True)
    correct_answer = models.CharField(max_length=200, blank=True, null=True)
    reward_coins = models.IntegerField(default=0)  # Monedas a ganar
    hint_text = models.TextField(blank=True, null=True)  # Pista
    hint_cost = models.IntegerField(default=30)  # Costo de la pista

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.session.title} ({self.get_item_type_display()}) - {self.title}"

class FinalExamQuestion(models.Model):
    QUESTION_TYPES = (
        ('choice', 'Selección Simple'),
        ('text', 'Respuesta Escrita'),
    )
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='final_questions')
    question_text = models.CharField(max_length=500)
    question_type = models.CharField(max_length=20, choices=QUESTION_TYPES, default='choice')
    option_a = models.CharField(max_length=200, blank=True, null=True)
    option_b = models.CharField(max_length=200, blank=True, null=True)
    option_c = models.CharField(max_length=200, blank=True, null=True)
    option_d = models.CharField(max_length=200, blank=True, null=True)
    correct_answer = models.CharField(max_length=200)

    def __str__(self):
        return f"Examen Final: {self.course.title} - {self.question_text[:50]}"

class UserSessionProgress(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='session_progress')
    session = models.ForeignKey(Session, on_delete=models.CASCADE)
    completed = models.BooleanField(default=False)
    completed_items = models.ManyToManyField(ContentItem, related_name='completed_by_users', blank=True)
    unlocked_hints = models.ManyToManyField(ContentItem, related_name='hints_unlocked_by_users', blank=True)
    completed_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user', 'session')

    def __str__(self):
        return f"{self.user.username} - {self.session.title} - Completado: {self.completed}"

class UserCourseProgress(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='course_progress')
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    completed = models.BooleanField(default=False)
    exam_passed = models.BooleanField(default=False)
    score = models.IntegerField(default=0)  # Puntuación final en porcentaje (0-100)
    completed_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user', 'course')

    def __str__(self):
        return f"{self.user.username} - {self.course.title} - Examen: {self.exam_passed}"

class Reward(models.Model):
    TYPE_CHOICES = (
        ('badge', 'Medalla de Curso'),
        ('title', 'Título Profesional'),
        ('milestone', 'Hito de Logro'),
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='rewards')
    title = models.CharField(max_length=150)
    description = models.CharField(max_length=300)
    reward_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='badge')
    icon = models.CharField(max_length=50, default='🏅')
    date_earned = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.title}"

# Señales para auto-crear/guardar el Profile del usuario
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.get_or_create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    profile, created = Profile.objects.get_or_create(user=instance)
    profile.save()

class PasswordResetCode(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reset_codes')
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.code}"

