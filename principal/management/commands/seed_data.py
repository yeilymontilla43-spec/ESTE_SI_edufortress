from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from principal.models import Profile, Course, Session, ContentItem, FinalExamQuestion

class Command(BaseCommand):
    help = 'Puebla la base de datos con cursos, sesiones, elementos del carrusel y preguntas de examen final.'

    def handle(self, *args, **options):
        self.stdout.write('Iniciando carga de datos semilla con el nuevo formato...')

        # 1. Crear usuarios de prueba
        admin_user, created = User.objects.get_or_create(username='admin', email='admin@edufortress.com')
        if created:
            admin_user.set_password('AdminPassword123!')
            admin_user.save()
            profile = admin_user.profile
            profile.role = 'admin'
            profile.age = 35
            profile.coins = 100
            profile.save()
            self.stdout.write(self.style.SUCCESS('Creado usuario administrador: admin / AdminPassword123!'))
        else:
            self.stdout.write('El usuario admin ya existe.')

        student_user, created = User.objects.get_or_create(username='empleado', email='empleado@empresa.com')
        if created:
            student_user.set_password('Empleado123!')
            student_user.save()
            profile = student_user.profile
            profile.role = 'student'
            profile.age = 25
            profile.coins = 0  # Inicia con 0 monedas
            profile.save()
            self.stdout.write(self.style.SUCCESS('Creado usuario estudiante: empleado / Empleado123!'))
        else:
            self.stdout.write('El usuario empleado ya existe.')

        # 2. Limpiar cursos antiguos para evitar duplicidad
        Course.objects.all().delete()

        # 3. Crear Curso 1: Fundamentos de Ciberseguridad
        c1 = Course.objects.create(
            title='Fundamentos de Ciberseguridad',
            description='Aprende los pilares básicos de la seguridad informática, cómo proteger tu entorno digital corporativo y evitar los riesgos informáticos más comunes.',
            icon='🛡️'
        )

        # C1 - Sesión 1
        c1_s1 = Session.objects.create(
            course=c1,
            title='Sesión 1: Higiene Digital y Amenazas',
            order=1
        )

        # Contenidos C1 - S1
        ContentItem.objects.create(
            session=c1_s1,
            title='Introducción a la Ciberdefensa',
            item_type='video',
            media_url='https://www.youtube.com/embed/dQw4w9WgXcQ',
            order=1
        )

        ContentItem.objects.create(
            session=c1_s1,
            title='La Tríada CIA (Confidencialidad, Integridad, Disponibilidad)',
            item_type='presentation',
            content_text='''La Tríada CIA es la base fundamental de toda estrategia de ciberseguridad profesional. Consta de tres pilares esenciales:
            
1. **Confidencialidad**: Garantizar que la información sea accesible únicamente por las personas autorizadas. Esto evita la fuga o robo de datos confidenciales de la empresa. Se logra mediante cifrado y controles de acceso estrictos.

2. **Integridad**: Asegurar que los datos se mantengan exactos, completos y sin alteraciones no autorizadas desde su origen hasta su destino. Se protege con firmas digitales, hashes de verificación y copias de seguridad consistentes.

3. **Disponibilidad**: Garantizar que los usuarios autorizados tengan acceso ininterrumpido a la información y recursos de red cuando lo necesiten. Los ataques cibernéticos como la denegación de servicio (DDoS) o el secuestro de datos por Ransomware quiebran este pilar.
            
Mantener el balance de la Tríada CIA asegura que tu empresa opere con total confianza y resiliencia ante amenazas cibernéticas.''',
            order=2
        )

        ContentItem.objects.create(
            session=c1_s1,
            title='Quiz: Tríada CIA',
            item_type='quiz',
            question_type='choice',
            option_a='Cifrado, Inteligencia y Auditoría',
            option_b='Confidencialidad, Integridad y Disponibilidad',
            option_c='Control, Identidad y Autorización',
            option_d='Cortafuegos, Inspección y Antivirus',
            correct_answer='B',
            reward_coins=5,
            hint_text='Piensa en el acrónimo CIA en inglés: Confidentiality, Integrity, Availability.',
            hint_cost=10,
            order=3
        )

        ContentItem.objects.create(
            session=c1_s1,
            title='Ingeniería Social y Phishing',
            item_type='board_written',
            content_text='''La Ingeniería Social es el arte de manipular y engañar a las personas para que revelen información confidencial, descarguen archivos maliciosos o den acceso a sistemas seguros. Los ciberdelincuentes explotan el "eslabón más débil": el factor humano.
            
El Phishing es el subtipo más común de ingeniería social. Consiste en el envío de correos electrónicos fraudulentos diseñados para parecer de fuentes confiables (como tu banco, soporte técnico interno de la empresa, o directivos).
            
Cómo detectar un correo de Phishing:
- Sentido de urgencia extrema: Intentan que entres en pánico para que actúes rápido sin pensar.
- Dirección de remitente extraña: El nombre dice ser de tu empresa, pero el dominio real es extraño.
- Enlaces sospechosos: Posar el cursor sobre el enlace revela que apunta a una dirección externa o extraña.''',
            order=4
        )

        ContentItem.objects.create(
            session=c1_s1,
            title='Quiz: Detección de Phishing',
            item_type='quiz',
            question_type='choice',
            option_a='Hacer clic rápidamente en el enlace para evitar que mi cuenta sea bloqueada.',
            option_b='Ignorar la advertencia, no hacer clic, y verificar directamente con el equipo de soporte técnico oficial.',
            option_c='Responder al correo electrónico solicitando confirmación de identidad adjuntando mi contraseña actual.',
            option_d='Reenviar el correo a todos los clientes de la empresa para advertirles.',
            correct_answer='B',
            reward_coins=5,
            hint_text='Ante la sospecha de fraude, nunca interactúes con el correo y valida por canales directos y conocidos.',
            hint_cost=10,
            order=5
        )

        ContentItem.objects.create(
            session=c1_s1,
            title='Contraseñas Fuertes y Autenticación de Doble Factor (2FA)',
            item_type='presentation',
            content_text='''Las contraseñas débiles son como dejar la puerta de tu casa sin cerrojo. Para un atacante, adivinar o forzar una contraseña como "123456" o "empresa2026" toma menos de un segundo gracias a herramientas automatizadas.
            
Reglas para una Contraseña Segura:
- Longitud: Mínimo 12 caracteres.
- Complejidad: Combina mayúsculas, minúsculas, números y caracteres especiales (como @, $, %, !).
- No reutilización: Nunca uses la misma contraseña de tu correo de trabajo en tus redes sociales personales.
            
El Doble Factor de Autenticación (2FA):
Es la barrera de seguridad más efectiva. Requiere dos pruebas diferentes de identidad antes de permitir el acceso:
1. Algo que sabes (tu contraseña).
2. Algo que tienes (tu teléfono inteligente que recibe un código de un solo uso o una notificación push).''',
            order=6
        )

        ContentItem.objects.create(
            session=c1_s1,
            title='Quiz: Importancia del 2FA',
            item_type='quiz',
            question_type='choice',
            option_a='Porque duplica la velocidad de conexión a internet del servidor.',
            option_b='Porque cifra permanentemente el disco duro de la computadora.',
            option_c='Porque añade una capa extra de verificación física, impidiendo el acceso incluso si logran robar tu contraseña.',
            option_d='Porque elimina automáticamente los virus del dispositivo.',
            correct_answer='C',
            reward_coins=5,
            hint_text='El 2FA exige una verificación de posesión (como tu celular), no solo de conocimiento (tu contraseña).',
            hint_cost=10,
            order=7
        )

        # C1 - Sesión 2
        c1_s2 = Session.objects.create(
            course=c1,
            title='Sesión 2: Protección de Dispositivos y Redes',
            order=2
        )

        ContentItem.objects.create(
            session=c1_s2,
            title='Tipos de Malware Comunes',
            item_type='presentation',
            content_text='''El término Malware proviene de "Malicious Software". Se refiere a cualquier programa diseñado con intenciones dañinas para infectar dispositivos, robar datos o secuestrar sistemas.
            
Principales Tipos:
1. Virus: Requiere que un usuario ejecute un archivo infectado para propagarse.
2. Gusanos (Worms): Se propagan por las redes automáticamente explotando vulnerabilidades sin intervención humana.
3. Troyanos: Se disfrazan de software legítimo. Una vez instalados, abren una puerta trasera secreta.
4. Ransomware: Cifra todos los archivos de tu computadora y de la red de la empresa, exigiendo un rescate económico para entregarte la clave de descifrado.''',
            order=1
        )

        ContentItem.objects.create(
            session=c1_s2,
            title='Quiz: El Peligro del Ransomware',
            item_type='quiz',
            question_type='choice',
            option_a='Robar sigilosamente ancho de banda del internet para minar monedas.',
            option_b='Cifrar los archivos y bases de datos del sistema para exigir un rescate monetario a cambio de la clave de acceso.',
            option_c='Hacerse pasar por un antivirus legítimo para desactivar los cortafuegos.',
            option_d='Mostrar anuncios publicitarios no deseados continuamente en la pantalla.',
            correct_answer='B',
            reward_coins=5,
            hint_text='Ransom en inglés significa rescate. El atacante retiene tu información hasta recibir un pago.',
            hint_cost=10,
            order=2
        )

        # Cuestionarios finales del Curso 1 (Examen Final)
        FinalExamQuestion.objects.create(
            course=c1,
            question_text='Si tu sistema sufre un ataque de Ransomware y todos tus reportes quedan cifrados con extensión ".locked", ¿qué pilar de la Tríada CIA se ha roto de forma inmediata?',
            question_type='choice',
            option_a='Confidencialidad',
            option_b='Integridad',
            option_c='Disponibilidad',
            option_d='No repudio',
            correct_answer='C'
        )

        FinalExamQuestion.objects.create(
            course=c1,
            question_text='Un atacante te llama fingiendo ser del equipo de soporte de Microsoft indicando que detectó una falla en tu máquina de la oficina y te pide instalar un software de control remoto. ¿Qué tipo de ataque estás experimentando?',
            question_type='choice',
            option_a='Phishing por correo electrónico',
            option_b='Ingeniería social y manipulación psicológica (Vishing)',
            option_c='Infección automática por Gusano informático',
            option_d='Ataque de inyección SQL de bases de datos',
            correct_answer='B'
        )

        FinalExamQuestion.objects.create(
            course=c1,
            question_text='Escribe el nombre del método de ataque por correo electrónico fraudulento que busca suplantar una entidad de confianza:',
            question_type='text',
            correct_answer='phishing'
        )

        FinalExamQuestion.objects.create(
            course=c1,
            question_text='¿Cuál es la mejor práctica para resguardar la información valiosa de tu empresa ante un ataque destructivo por ransomware?',
            question_type='choice',
            option_a='Pagar de inmediato la recompensa que piden los ciberatacantes.',
            option_b='Tener un sistema robusto de copias de seguridad (Backups) periódicas, almacenadas de forma aislada y fuera de la red principal.',
            option_c='Simplemente apagar la computadora y encenderla en modo seguro.',
            option_d='Cambiar el nombre de los archivos importantes por extensiones diferentes.',
            correct_answer='B'
        )

        # 4. Crear Curso 2: Ingeniería Social Avanzada
        c2 = Course.objects.create(
            title='Ingeniería Social Avanzada',
            description='Conoce a fondo las tácticas de manipulación psicológica que usan los atacantes más experimentados y aprende a defenderte de ellas.',
            icon='🧠'
        )

        # C2 - Sesión 1
        c2_s1 = Session.objects.create(
            course=c2,
            title='Sesión 1: Manipulación Psicológica',
            order=1
        )

        ContentItem.objects.create(
            session=c2_s1,
            title='Los Principios de Influencia de Cialdini',
            item_type='presentation',
            content_text='''Los ingenieros sociales no solo conocen de computadoras; sobre todo entienden la psicología humana. Usualmente explotan principios psicológicos específicos para doblegar la resistencia de un empleado:
            
1. Autoridad: Tendemos a obedecer a figuras de poder de manera automática. El atacante simulará ser el CEO de la empresa o un auditor externo.
2. Urgencia y Escasez: Al hacernos creer que el tiempo corre, nuestra toma de decisiones racional se bloquea y actuamos guiados por la emoción.
3. Aprobación Social / Simpatía: Si nos caen bien u actúan de manera amigable, nos sentimos inclinados a colaborar sin cuestionar.
4. Reciprocidad: Darnos un pequeño favor o regalo inicial para hacernos sentir en deuda y luego pedir un favor mayor.''',
            order=1
        )

        ContentItem.objects.create(
            session=c2_s1,
            title='Quiz: Principio de Autoridad',
            item_type='quiz',
            question_type='choice',
            option_a='Porque se basan en el principio de Autoridad para infundir temor y sumisión automática.',
            option_b='Porque los directivos tienen contraseñas más fáciles de descifrar por fuerza bruta.',
            option_c='Porque no conocen a otros miembros de la organización.',
            option_d='Porque los sistemas de correo no filtran mensajes de cargos altos.',
            correct_answer='A',
            reward_coins=5,
            hint_text='El ser humano está condicionado a obedecer instrucciones de líderes y figuras de rango superior.',
            hint_cost=10,
            order=2
        )

        # Cuestionarios finales del Curso 2
        FinalExamQuestion.objects.create(
            course=c2,
            question_text='¿Cuál de los siguientes es el principio psicológico donde un atacante nos ofrece ayuda gratuita para resolver un problema informático ficticio, haciéndonos sentir comprometidos a revelar información posteriormente?',
            question_type='choice',
            option_a='Escasez',
            option_b='Autoridad',
            option_c='Reciprocidad',
            option_d='Consistencia',
            correct_answer='C'
        )

        FinalExamQuestion.objects.create(
            course=c2,
            question_text='Escribe en una sola palabra el principio de influencia basado en la prisa o el miedo a perder una oportunidad:',
            question_type='text',
            correct_answer='urgencia'
        )

        self.stdout.write(self.style.SUCCESS('¡Base de datos sembrada con éxito con la nueva estructura!'))
