from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.contrib import messages
from .models import Profile, Course, Session, ContentItem, FinalExamQuestion, UserSessionProgress, UserCourseProgress, Reward

def inicio(request):
    if request.user.is_authenticated:
        if hasattr(request.user, 'profile') and request.user.profile.role == 'admin':
            return redirect('admin_dashboard')
        return redirect('student_dashboard')
    cursos = Course.objects.all()
    return render(request, 'index.html', {'cursos': cursos})

def vista_login(request):
    if request.user.is_authenticated:
        if hasattr(request.user, 'profile') and request.user.profile.role == 'admin':
            return redirect('admin_dashboard')
        return redirect('student_dashboard')

    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'register':
            first_name = request.POST.get('first_name')
            last_name = request.POST.get('last_name')
            age = request.POST.get('age')
            username = request.POST.get('username')
            email = request.POST.get('email')
            password = request.POST.get('password')
            confirm_password = request.POST.get('confirm_password')

            if password != confirm_password:
                messages.error(request, 'Las contraseñas no coinciden.')
                return render(request, 'login.html')

            if User.objects.filter(username=username).exists():
                messages.error(request, 'El nombre de usuario ya está registrado.')
                return render(request, 'login.html')

            if User.objects.filter(email=email).exists():
                messages.error(request, 'El correo electrónico ya está registrado.')
                return render(request, 'login.html')

            try:
                user = User.objects.create_user(
                    username=username, 
                    email=email, 
                    password=password,
                    first_name=first_name,
                    last_name=last_name
                )
                profile = user.profile
                profile.age = int(age) if age else None
                profile.role = 'student'
                profile.save()

                login(request, user)
                messages.success(request, f'¡Bienvenido a EduFortress, {first_name}!')
                return redirect('student_dashboard')
            except Exception as e:
                messages.error(request, f'Error al registrar el usuario: {str(e)}')
                return render(request, 'login.html')

        elif action == 'login':
            username = request.POST.get('username')
            password = request.POST.get('password')
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                profile, created = Profile.objects.get_or_create(user=user)
                if profile.role == 'admin':
                    return redirect('admin_dashboard')
                return redirect('student_dashboard')
            else:
                messages.error(request, 'Usuario o contraseña incorrectos.')
                return render(request, 'login.html')

    return render(request, 'login.html')

def vista_logout(request):
    logout(request)
    messages.success(request, 'Sesión cerrada correctamente.')
    return redirect('index')

import random
from django.utils import timezone
from datetime import timedelta
from .models import PasswordResetCode

def recuperar_password_view(request):
    if request.method == 'GET':
        return render(request, 'recuperar_password.html', {'step': 1})
        
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'request_code':
            email = request.POST.get('email')
            try:
                user = User.objects.get(email=email)
                # Generar código de 6 dígitos
                code = str(random.randint(100000, 999999))
                # Limpiar códigos anteriores del usuario
                PasswordResetCode.objects.filter(user=user).delete()
                # Guardar nuevo código
                PasswordResetCode.objects.create(user=user, code=code)
                
                # Enviar correo (Simulado por consola)
                print("="*50)
                print(f"CÓDIGO DE RECUPERACIÓN PARA {email}: {code}")
                print("="*50)
                
                messages.success(request, f'Se ha enviado un código de 6 dígitos a {email}')
                return render(request, 'recuperar_password.html', {'step': 2, 'email': email})
                
            except User.DoesNotExist:
                messages.error(request, 'No existe una cuenta con ese correo electrónico.')
                return render(request, 'recuperar_password.html', {'step': 1})
                
        elif action == 'verify_code':
            email = request.POST.get('email')
            code = request.POST.get('code')
            new_password = request.POST.get('new_password')
            confirm_password = request.POST.get('confirm_password')
            
            if new_password != confirm_password:
                messages.error(request, 'Las contraseñas no coinciden.')
                return render(request, 'recuperar_password.html', {'step': 2, 'email': email})
                
            try:
                user = User.objects.get(email=email)
                reset_code = PasswordResetCode.objects.filter(user=user).last()
                
                if reset_code and reset_code.code == code:
                    # Verificar expiración (ej. 15 minutos)
                    if timezone.now() > reset_code.created_at + timedelta(minutes=15):
                        messages.error(request, 'El código ha expirado. Solicita uno nuevo.')
                        return render(request, 'recuperar_password.html', {'step': 1})
                        
                    # Todo bien, cambiar contraseña
                    user.set_password(new_password)
                    user.save()
                    reset_code.delete()  # Limpiar código
                    
                    messages.success(request, 'Contraseña actualizada con éxito. Ahora puedes iniciar sesión.')
                    return redirect('login')
                else:
                    messages.error(request, 'El código es incorrecto.')
                    return render(request, 'recuperar_password.html', {'step': 2, 'email': email})
                    
            except User.DoesNotExist:
                messages.error(request, 'Error al procesar la solicitud.')
                return render(request, 'recuperar_password.html', {'step': 1})

@login_required
def student_dashboard(request):
    profile = get_object_or_404(Profile, user=request.user)
    if profile.role == 'admin':
        return redirect('admin_dashboard')

    cursos = Course.objects.all()
    recompensas = Reward.objects.filter(user=request.user).order_by('-date_earned')
    medallas = Reward.objects.filter(user=request.user, reward_type='badge').order_by('-date_earned')
    
    progreso_cursos = {}
    cursos_en_progreso = []
    cursos_disponibles = []
    cursos_terminados = []

    for curso in cursos:
        sessions = curso.sessions.all()
        total_sessions = sessions.count()
        completed_sessions = UserSessionProgress.objects.filter(
            user=request.user, 
            session__in=sessions, 
            completed=True
        ).count()

        pct = int((completed_sessions / total_sessions) * 100) if total_sessions > 0 else 0
        curso_progress = UserCourseProgress.objects.filter(user=request.user, course=curso, exam_passed=True).exists()
        
        progreso_cursos[curso.id] = {
            'pct': pct,
            'completed_sessions': completed_sessions,
            'total_sessions': total_sessions,
            'exam_passed': curso_progress
        }

        if curso_progress:
            cursos_terminados.append(curso)
        elif pct > 0:
            cursos_en_progreso.append(curso)
        else:
            cursos_disponibles.append(curso)

    context = {
        'profile': profile,
        'cursos': cursos,
        'cursos_en_progreso': cursos_en_progreso,
        'cursos_disponibles': cursos_disponibles,
        'cursos_terminados': cursos_terminados,
        'recompensas': recompensas,
        'medallas': medallas,
        'progreso_cursos': progreso_cursos
    }
    return render(request, 'panel/student_dashboard.html', context)

@login_required
def admin_dashboard(request):
    profile = get_object_or_404(Profile, user=request.user)
    if profile.role != 'admin':
        return redirect('student_dashboard')

    estudiantes = Profile.objects.filter(role='student')
    total_estudiantes = estudiantes.count()
    total_cursos = Course.objects.count()
    
    xp_promedio = 0
    if total_estudiantes > 0:
        total_xp = sum(e.xp for e in estudiantes)
        xp_promedio = int(total_xp / total_estudiantes)

    lista_estudiantes = []
    for est in estudiantes:
        sesiones_completadas = UserSessionProgress.objects.filter(user=est.user, completed=True).count()
        examenes_aprobados = UserCourseProgress.objects.filter(user=est.user, exam_passed=True).count()
        lista_estudiantes.append({
            'username': est.user.username,
            'nombre': f"{est.user.first_name} {est.user.last_name}",
            'edad': est.age,
            'xp': est.xp,
            'coins': est.coins,
            'sesiones': sesiones_completadas,
            'examenes': examenes_aprobados
        })

    cursos = Course.objects.all()

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'crear_curso':
            title = request.POST.get('title')
            description = request.POST.get('description', '')
            if title:
                curso = Course.objects.create(title=title, description=description, icon='🛡️')
                messages.success(request, f'Curso "{title}" creado con éxito. Ahora puedes configurarlo.')
                return redirect('admin_curso_detalle', course_id=curso.id)

    context = {
        'profile': profile,
        'total_estudiantes': total_estudiantes,
        'total_cursos': total_cursos,
        'xp_promedio': xp_promedio,
        'estudiantes': lista_estudiantes,
        'cursos': cursos
    }
    return render(request, 'panel/admin_dashboard.html', context)

@login_required
def admin_curso_detalle(request, course_id):
    profile = get_object_or_404(Profile, user=request.user)
    if profile.role != 'admin':
        return redirect('student_dashboard')

    course = get_object_or_404(Course, id=course_id)

    if request.method == 'POST':
        action = request.POST.get('action')

        # 0. Editar Curso
        if action == 'editar_curso':
            course.title = request.POST.get('title', course.title)
            course.description = request.POST.get('description', course.description)
            course.save()
            messages.success(request, 'Curso actualizado con éxito.')
            return redirect('admin_curso_detalle', course_id=course.id)
            
        # 0.5. Eliminar Curso
        elif action == 'eliminar_curso':
            title = course.title
            course.delete()
            messages.success(request, f'El curso "{title}" ha sido eliminado con éxito.')
            return redirect('admin_dashboard')
        
        # 1. Crear Sesión
        elif action == 'crear_sesion':
            title = request.POST.get('title')
            order = request.POST.get('order', 1)
            file_upload = request.FILES.get('file_upload')
            if title:
                Session.objects.create(course=course, title=title, order=order, file_upload=file_upload)
                messages.success(request, f'Sesión "{title}" agregada con éxito.')
            return redirect('admin_curso_detalle', course_id=course.id)

        # 2. Editar Sesión
        elif action == 'editar_sesion':
            session_id = request.POST.get('session_id')
            sesion = get_object_or_404(Session, id=session_id, course=course)
            sesion.title = request.POST.get('title', sesion.title)
            sesion.order = request.POST.get('order', sesion.order)
            if 'file_upload' in request.FILES:
                sesion.file_upload = request.FILES['file_upload']
            sesion.save()
            messages.success(request, 'Sesión actualizada con éxito.')
            return redirect('admin_curso_detalle', course_id=course.id)

        # 3. Eliminar Sesión
        elif action == 'eliminar_sesion':
            session_id = request.POST.get('session_id')
            session_obj = get_object_or_404(Session, id=session_id, course=course)
            session_obj.delete()
            messages.success(request, 'Sesión eliminada de la base de datos.')
            return redirect('admin_curso_detalle', course_id=course.id)

        # 4. Crear Pregunta Examen Final
        elif action == 'crear_pregunta_final':
            question_text = request.POST.get('question_text')
            question_type = request.POST.get('question_type', 'choice')
            correct_answer = request.POST.get('correct_answer')
            
            if question_text and correct_answer:
                FinalExamQuestion.objects.create(
                    course=course,
                    question_text=question_text,
                    question_type=question_type,
                    option_a=request.POST.get('option_a', ''),
                    option_b=request.POST.get('option_b', ''),
                    option_c=request.POST.get('option_c', ''),
                    option_d=request.POST.get('option_d', ''),
                    correct_answer=correct_answer
                )
                messages.success(request, 'Pregunta añadida al examen final.')
            return redirect('admin_curso_detalle', course_id=course.id)

        # 5. Editar Pregunta Examen Final
        elif action == 'editar_pregunta_final':
            q_id = request.POST.get('question_id')
            q_obj = get_object_or_404(FinalExamQuestion, id=q_id, course=course)
            q_obj.question_text = request.POST.get('question_text', q_obj.question_text)
            q_obj.question_type = request.POST.get('question_type', q_obj.question_type)
            q_obj.option_a = request.POST.get('option_a', q_obj.option_a)
            q_obj.option_b = request.POST.get('option_b', q_obj.option_b)
            q_obj.option_c = request.POST.get('option_c', q_obj.option_c)
            q_obj.option_d = request.POST.get('option_d', q_obj.option_d)
            q_obj.correct_answer = request.POST.get('correct_answer', q_obj.correct_answer)
            q_obj.save()
            messages.success(request, 'Pregunta de examen actualizada.')
            return redirect('admin_curso_detalle', course_id=course.id)

        # 6. Eliminar Pregunta Examen Final
        elif action == 'eliminar_pregunta_final':
            q_id = request.POST.get('question_id')
            q_obj = get_object_or_404(FinalExamQuestion, id=q_id, course=course)
            q_obj.delete()
            messages.success(request, 'Pregunta de examen eliminada.')
            return redirect('admin_curso_detalle', course_id=course.id)

    sesiones = course.sessions.all().order_by('order')
    preguntas_finales = course.final_questions.all()

    context = {
        'profile': profile,
        'course': course,
        'sesiones': sesiones,
        'preguntas_finales': preguntas_finales
    }
    return render(request, 'panel/admin_curso_detalle.html', context)

@login_required
def admin_sesion_detalle(request, session_id):
    profile = get_object_or_404(Profile, user=request.user)
    if profile.role != 'admin':
        return redirect('student_dashboard')

    session = get_object_or_404(Session, id=session_id)
    course = session.course

    if request.method == 'POST':
        action = request.POST.get('action')
        
        # 1. Crear ContentItem
        if action == 'crear_item':
            title = request.POST.get('title')
            item_type = request.POST.get('item_type')
            order = request.POST.get('order', 1)
            
            if title and item_type:
                ContentItem.objects.create(
                    session=session,
                    title=title,
                    item_type=item_type,
                    content_text=request.POST.get('content_text', ''),
                    media_url=request.POST.get('media_url', ''),
                    order=order,
                    question_type=request.POST.get('question_type', 'choice'),
                    option_a=request.POST.get('option_a', ''),
                    option_b=request.POST.get('option_b', ''),
                    option_c=request.POST.get('option_c', ''),
                    option_d=request.POST.get('option_d', ''),
                    correct_answer=request.POST.get('correct_answer', ''),
                    reward_coins=int(request.POST.get('reward_coins', 0)),
                    hint_text=request.POST.get('hint_text', ''),
                    hint_cost=int(request.POST.get('hint_cost', 30))
                )
                messages.success(request, f'Elemento "{title}" agregado a la sesión.')
            return redirect('admin_sesion_detalle', session_id=session.id)

        # 2. Editar ContentItem
        elif action == 'editar_item':
            item_id = request.POST.get('item_id')
            item_obj = get_object_or_404(ContentItem, id=item_id, session=session)
            item_obj.title = request.POST.get('title', item_obj.title)
            item_obj.order = request.POST.get('order', item_obj.order)
            item_obj.content_text = request.POST.get('content_text', item_obj.content_text)
            item_obj.media_url = request.POST.get('media_url', item_obj.media_url)
            
            if item_obj.item_type == 'quiz':
                item_obj.question_type = request.POST.get('question_type', item_obj.question_type)
                item_obj.option_a = request.POST.get('option_a', item_obj.option_a)
                item_obj.option_b = request.POST.get('option_b', item_obj.option_b)
                item_obj.option_c = request.POST.get('option_c', item_obj.option_c)
                item_obj.option_d = request.POST.get('option_d', item_obj.option_d)
                item_obj.correct_answer = request.POST.get('correct_answer', item_obj.correct_answer)
                item_obj.reward_coins = int(request.POST.get('reward_coins', item_obj.reward_coins))
                item_obj.hint_text = request.POST.get('hint_text', item_obj.hint_text)
                item_obj.hint_cost = int(request.POST.get('hint_cost', item_obj.hint_cost))
            
            item_obj.save()
            messages.success(request, 'Contenido de sesión actualizado.')
            return redirect('admin_sesion_detalle', session_id=session.id)

        # 3. Eliminar ContentItem
        elif action == 'eliminar_item':
            item_id = request.POST.get('item_id')
            item_obj = get_object_or_404(ContentItem, id=item_id, session=session)
            item_obj.delete()
            messages.success(request, 'Elemento eliminado de la sesión.')
            return redirect('admin_sesion_detalle', session_id=session.id)

    items = session.items.all().order_by('order')

    context = {
        'profile': profile,
        'session': session,
        'course': course,
        'items': items
    }
    return render(request, 'panel/admin_sesion_detalle.html', context)

@login_required
def generar_examen_automatico(request, course_id):
    profile = get_object_or_404(Profile, user=request.user)
    if profile.role != 'admin':
        return redirect('student_dashboard')

    course = get_object_or_404(Course, id=course_id)
    
    # Obtener todas las preguntas de tipo quiz de los ContentItems de las sesiones
    quizzes = ContentItem.objects.filter(session__course=course, item_type='quiz')
    
    if not quizzes.exists():
        messages.warning(request, 'No hay preguntas interactivas en las sesiones de este curso para autogenerar.')
        return redirect('admin_curso_detalle', course_id=course.id)

    # Eliminar las preguntas del examen final anteriores para regenerar
    course.final_questions.all().delete()

    created_count = 0
    for q in quizzes:
        FinalExamQuestion.objects.create(
            course=course,
            question_text=q.title,
            question_type=q.question_type or 'choice',
            option_a=q.option_a,
            option_b=q.option_b,
            option_c=q.option_c,
            option_d=q.option_d,
            correct_answer=q.correct_answer
        )
        created_count += 1

    messages.success(request, f'Se han clonado {created_count} preguntas desde las sesiones al Examen Final.')
    return redirect('admin_curso_detalle', course_id=course.id)

@login_required
def ver_sesion(request, session_id):
    profile = get_object_or_404(Profile, user=request.user)
    if profile.role == 'admin':
        return redirect('admin_dashboard')

    session = get_object_or_404(Session, id=session_id)
    course = session.course
    items = session.items.all().order_by('order')

    # Obtener progreso
    progreso, created = UserSessionProgress.objects.get_or_create(user=request.user, session=session)
    items_completados_ids = list(progreso.completed_items.values_list('id', flat=True))
    pistas_desbloqueadas_ids = list(progreso.unlocked_hints.values_list('id', flat=True))

    context = {
        'profile': profile,
        'session': session,
        'course': course,
        'items': items,
        'items_completados_ids': items_completados_ids,
        'pistas_desbloqueadas_ids': pistas_desbloqueadas_ids,
        'progreso': progreso
    }
    return render(request, 'panel/ver_sesion.html', context)

@login_required
def registrar_progreso_item(request):
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Método no permitido.'}, status=405)
    
    item_id = request.POST.get('item_id')
    item = get_object_or_404(ContentItem, id=item_id)
    session = item.session
    profile = request.user.profile
    
    progreso, created = UserSessionProgress.objects.get_or_create(user=request.user, session=session)
    
    # Agregar el item a completados
    was_completed = progreso.completed_items.filter(id=item.id).exists()
    if not was_completed:
        progreso.completed_items.add(item)
        
        # Incrementar contador de leídos en el perfil
        profile.chapters_read_count += 1
        profile.save()
        
    # Verificar si toda la sesión se completó
    total_items = session.items.count()
    completed_items_count = progreso.completed_items.count()
    
    session_completed = (completed_items_count == total_items)
    was_session_completed_already = progreso.completed

    if session_completed and not was_session_completed_already:
        progreso.completed = True
        progreso.save()
        profile.xp += 20  # Recompensa base por terminar sesión
        profile.save()
        
        # Guardar hito de logro
        Reward.objects.create(
            user=request.user,
            title=f"Sesión Completada: {session.title[:30]}",
            description=f"Finalizó exitosamente el carrusel completo de la sesión y ganó 20 XP.",
            reward_type='milestone',
            icon='📖'
        )

    return JsonResponse({
        'success': True,
        'session_completed': session_completed and not was_session_completed_already,
        'xp_earned': 20 if (session_completed and not was_session_completed_already) else 0
    })

@login_required
def comprobar_quiz_sesion(request, item_id):
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Método no permitido.'}, status=405)

    item = get_object_or_404(ContentItem, id=item_id, item_type='quiz')
    session = item.session
    profile = request.user.profile
    
    progreso, created = UserSessionProgress.objects.get_or_create(user=request.user, session=session)
    action = request.POST.get('action')

    # Caso 1: Desbloquear Pista
    if action == 'unlock_hint':
        # Validar si ya está desbloqueada
        if progreso.unlocked_hints.filter(id=item.id).exists():
            return JsonResponse({'success': True, 'hint_text': item.hint_text})
        
        # Validar saldo de monedas
        if profile.coins < item.hint_cost:
            return JsonResponse({'success': False, 'message': f'Monedas insuficientes. La pista cuesta {item.hint_cost} monedas y tienes {profile.coins}.'})
        
        # Descontar y registrar
        profile.coins -= item.hint_cost
        profile.save()
        progreso.unlocked_hints.add(item)
        
        return JsonResponse({
            'success': True,
            'hint_text': item.hint_text,
            'remaining_coins': profile.coins
        })

    # Caso 2: Enviar Respuesta
    elif action == 'submit':
        user_answer = request.POST.get('answer', '').strip().lower()
        correct_answer = item.correct_answer.strip().lower()
        
        is_correct = (user_answer == correct_answer)
        
        if is_correct:
            was_item_completed = progreso.completed_items.filter(id=item.id).exists()
            coins_earned = 0
            
            if not was_item_completed:
                progreso.completed_items.add(item)
                coins_earned = item.reward_coins
                profile.coins += coins_earned
                profile.xp += 10 # Pequeña recompensa de XP por quiz
                profile.save()
            
            # Verificar si se completó la sesión
            total_items = session.items.count()
            completed_items_count = progreso.completed_items.count()
            session_completed = (completed_items_count == total_items)
            
            was_session_completed_already = progreso.completed
            session_newly_completed = False
            
            if session_completed and not was_session_completed_already:
                progreso.completed = True
                progreso.save()
                profile.xp += 20
                profile.save()
                session_newly_completed = True
                
                Reward.objects.create(
                    user=request.user,
                    title=f"Sesión Completada: {session.title[:30]}",
                    description=f"Finalizó exitosamente el carrusel completo de la sesión y ganó 20 XP.",
                    reward_type='milestone',
                    icon='📖'
                )

            return JsonResponse({
                'success': True,
                'message': '¡Respuesta Correcta!',
                'coins_earned': coins_earned,
                'total_coins': profile.coins,
                'session_completed': session_newly_completed
            })
        else:
            return JsonResponse({
                'success': False,
                'message': 'Respuesta incorrecta. Revisa el contenido e inténtalo de nuevo.'
            })

    return JsonResponse({'success': False, 'message': 'Acción inválida.'}, status=400)

@login_required
def ver_examen_final(request, course_id):
    profile = get_object_or_404(Profile, user=request.user)
    if profile.role == 'admin':
        return redirect('admin_dashboard')

    course = get_object_or_404(Course, id=course_id)
    
    # Validar que completara todas las sesiones
    sessions = course.sessions.all()
    total_sessions = sessions.count()
    completed_sessions = UserSessionProgress.objects.filter(
        user=request.user, 
        session__in=sessions, 
        completed=True
    ).count()
    
    if completed_sessions < total_sessions or total_sessions == 0:
        messages.warning(request, 'Debes completar todas las sesiones del curso antes de realizar el examen final.')
        return redirect('student_dashboard')

    preguntas = course.final_questions.all()
    
    context = {
        'course': course,
        'preguntas': preguntas,
        'profile': profile
    }
    return render(request, 'panel/ver_examen_final.html', context)

@login_required
def procesar_examen_final(request, course_id):
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Método no permitido.'}, status=405)

    course = get_object_or_404(Course, id=course_id)
    profile = request.user.profile
    preguntas = course.final_questions.all()
    
    if not preguntas.exists():
        return JsonResponse({'success': False, 'message': 'Este curso no cuenta con un examen final configurado.'})
        
    total_questions = preguntas.count()
    correct_count = 0
    
    for q in preguntas:
        user_ans = request.POST.get(f'question_{q.id}', '').strip().lower()
        correct_ans = q.correct_answer.strip().lower()
        if user_ans == correct_ans:
            correct_count += 1
            
    # Calcular puntaje en escala de 100
    score = int((correct_count / total_questions) * 100) if total_questions > 0 else 0
    passed = (score >= 70)
    
    if passed:
        progreso, created = UserCourseProgress.objects.get_or_create(user=request.user, course=course)
        was_passed = progreso.exam_passed
        
        if not was_passed:
            progreso.completed = True
            progreso.exam_passed = True
            progreso.score = score
            progreso.save()
            
            # Recompensas: 90 monedas y Medalla
            profile.coins += 90
            profile.xp += 150
            profile.save()
            
            titulo_medalla = f"Medalla de {course.title[:30]}"
            Reward.objects.create(
                user=request.user,
                title=titulo_medalla,
                description=f"Aprobó exitosamente el examen final de {course.title} con una nota de {score}%.",
                reward_type='badge',
                icon='🥇'
            )
            
            # Crear título profesional también
            Reward.objects.create(
                user=request.user,
                title=f"Certificado: Guardián de {course.title[:30]}",
                description=f"Egresado del entrenamiento corporativo {course.title}.",
                reward_type='title',
                icon='🎓'
            )

            return JsonResponse({
                'success': True,
                'message': f'¡Excelente! Aprobaste con {score}% ({correct_count}/{total_questions} respuestas correctas).',
                'score': score,
                'coins_earned': 90,
                'badge': titulo_medalla,
                'xp_earned': 150
            })
        else:
            return JsonResponse({
                'success': True,
                'message': 'Ya habías aprobado esta prueba final anteriormente.',
                'score': score,
                'coins_earned': 0,
                'badge': None,
                'xp_earned': 0
            })
    else:
        return JsonResponse({
            'success': False,
            'message': f'Has obtenido un puntaje de {score}% ({correct_count}/{total_questions} respuestas correctas). La nota mínima para aprobar es 70%. Repasa el material y vuelve a intentarlo.'
        })

@login_required
def editar_avatar_color(request):
    if request.method == 'POST':
        color = request.POST.get('color')
        valid_colors = ['pink', 'purple', 'red', 'green', 'blue', 'orange', 'black']
        if color in valid_colors:
            profile = request.user.profile
            profile.avatar_color = color
            profile.save()
            return JsonResponse({'success': True})
    return JsonResponse({'success': False, 'message': 'Color inválido o método no permitido.'}, status=400)

@login_required
def ver_sesion(request, session_id):
    session_obj = get_object_or_404(Session, id=session_id)
    course = session_obj.course
    items = session_obj.items.all().order_by('order')
    
    # Obtener o crear progreso
    progress, created = UserSessionProgress.objects.get_or_create(user=request.user, session=session_obj)
    completed_items_ids = list(progress.completed_items.values_list('id', flat=True))
    unlocked_hints_ids = list(progress.unlocked_hints.values_list('id', flat=True))
    
    return render(request, 'panel/ver_sesion.html', {
        'session': session_obj,
        'course': course,
        'items': items,
        'completed_items_ids': completed_items_ids,
        'unlocked_hints_ids': unlocked_hints_ids,
        'profile': get_object_or_404(Profile, user=request.user)
    })

import json
from django.views.decorators.csrf import csrf_exempt

@login_required
@csrf_exempt
def registrar_progreso_item(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        item_id = data.get('item_id')
        item = get_object_or_404(ContentItem, id=item_id)
        progress, _ = UserSessionProgress.objects.get_or_create(user=request.user, session=item.session)
        
        progress.completed_items.add(item)
        
        # Comprobar si completó toda la sesión
        total_items = item.session.items.count()
        completed_count = progress.completed_items.count()
        if completed_count >= total_items:
            progress.completed = True
            progress.save()
            
            # Actualizar progreso del curso
            course_prog, _ = UserCourseProgress.objects.get_or_create(user=request.user, course=item.session.course)
            
            # Evaluar si completó todas las sesiones del curso
            total_sessions = item.session.course.sessions.count()
            completed_sessions = UserSessionProgress.objects.filter(user=request.user, session__course=item.session.course, completed=True).count()
            if completed_sessions >= total_sessions:
                # Significa que ya puede presentar el examen final (pct = 100%)
                course_prog.save()
                
        return JsonResponse({'success': True, 'session_completed': progress.completed})
    return JsonResponse({'success': False})

@login_required
@csrf_exempt
def comprobar_quiz_sesion(request, item_id):
    if request.method == 'POST':
        data = json.loads(request.body)
        action = data.get('action')
        item = get_object_or_404(ContentItem, id=item_id)
        profile = get_object_or_404(Profile, user=request.user)
        progress, _ = UserSessionProgress.objects.get_or_create(user=request.user, session=item.session)
        
        if action == 'buy_hint':
            if profile.coins >= item.hint_cost:
                profile.coins -= item.hint_cost
                profile.save()
                progress.unlocked_hints.add(item)
                return JsonResponse({'success': True, 'hint_text': item.hint_text, 'coins': profile.coins})
            else:
                return JsonResponse({'success': False, 'message': 'No tienes suficientes monedas.'})
                
        elif action == 'submit_answer':
            answer = data.get('answer', '').strip().lower()
            correct = item.correct_answer.strip().lower()
            if answer == correct:
                if item not in progress.completed_items.all():
                    profile.coins += item.reward_coins
                    profile.xp += 10
                    profile.save()
                    progress.completed_items.add(item)
                return JsonResponse({'success': True, 'coins': profile.coins, 'message': f'¡Respuesta correcta! +{item.reward_coins} monedas.'})
            else:
                return JsonResponse({'success': False, 'message': 'Respuesta incorrecta. Intenta de nuevo.'})
    return JsonResponse({'success': False})
