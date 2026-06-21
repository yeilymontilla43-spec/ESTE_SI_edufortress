from django.contrib import admin
from django.urls import path
from principal import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.inicio, name='index'),
    path('login/', views.vista_login, name='login'),
    path('logout/', views.vista_logout, name='logout'),
    path('recuperar-password/', views.recuperar_password_view, name='recuperar_password'),
    path('dashboard/', views.student_dashboard, name='student_dashboard'),
    path('dashboard/admin/', views.admin_dashboard, name='admin_dashboard'),
    
    # Rutas del Administrador para Cursos y Sesiones
    path('dashboard/admin/curso/<int:course_id>/', views.admin_curso_detalle, name='admin_curso_detalle'),
    path('dashboard/admin/sesion/<int:session_id>/', views.admin_sesion_detalle, name='admin_sesion_detalle'),
    path('dashboard/admin/curso/<int:course_id>/generar-examen/', views.generar_examen_automatico, name='generar_examen_automatico'),
    
    # Rutas del Estudiante para la Sesión (carrusel, videos, etc.)
    path('sesion/<int:session_id>/', views.ver_sesion, name='ver_sesion'),
    path('sesion/item/progress/', views.registrar_progreso_item, name='registrar_progreso_item'),
    path('sesion/item/<int:item_id>/quiz/', views.comprobar_quiz_sesion, name='comprobar_quiz_sesion'),
    
    # Rutas de la Prueba Final
    path('curso/<int:course_id>/examen-final/', views.ver_examen_final, name='ver_examen_final'),
    path('curso/<int:course_id>/examen-final/procesar/', views.procesar_examen_final, name='procesar_examen_final'),
    
    # Actualizar color avatar (AJAX)
    path('profile/update-color/', views.editar_avatar_color, name='editar_avatar_color'),
]

from django.conf import settings
from django.conf.urls.static import static
import os

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=os.path.join(settings.BASE_DIR, 'principal', 'static'))
