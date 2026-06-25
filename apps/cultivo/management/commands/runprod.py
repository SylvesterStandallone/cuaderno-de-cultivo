"""
Comando de management: runprod
==============================
Levanta el servidor en modo producción local:
  1. Inicia waitress (servidor WSGI Windows-compatible) en un hilo
  2. Abre el túnel ngrok apuntando al puerto 8000
  3. Captura la URL pública de ngrok
  4. Genera un JWT de larga duración para el superusuario
  5. Envía un email con el link de acceso directo
  6. Queda en espera hasta Ctrl+C

Uso:
    python manage.py runprod
"""
import smtplib
import threading
import time
from datetime import timedelta, datetime, timezone as dt_timezone
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from pyngrok import ngrok, conf as ngrok_conf
from rest_framework_simplejwt.tokens import AccessToken

# Puerto en el que escucha el servidor local
SERVER_PORT = 8000


def _iniciar_waitress(port: int) -> None:
    """Lanza waitress en el hilo actual. Bloquea hasta que el proceso termina."""
    from waitress import serve
    from config.wsgi import application

    print(f"[runprod] Waitress escuchando en 0.0.0.0:{port} ...")
    serve(application, host="0.0.0.0", port=port, threads=4)


def _generar_jwt(usuario) -> str:
    """Genera un JWT de larga duración para el usuario dado."""
    lifetime_days = getattr(settings, "SIMPLE_JWT", {}).get(
        "ACCESS_TOKEN_LIFETIME", timedelta(days=30)
    )
    token = AccessToken.for_user(usuario)
    # Extiende la expiración al valor configurado en settings
    token.set_exp(lifetime=lifetime_days)
    return str(token)


def _enviar_email(url_con_token: str) -> None:
    """Envía el link de acceso al destinatario configurado en .env."""
    host = settings.EMAIL_HOST
    port = settings.EMAIL_PORT
    user = settings.EMAIL_HOST_USER
    password = settings.EMAIL_HOST_PASSWORD
    destinatario = settings.EMAIL_DESTINATARIO

    if not all([host, port, user, password, destinatario]):
        print("[runprod] ⚠ Email no configurado — saltando envío.")
        return

    msg = MIMEMultipart("alternative")
    msg["Subject"] = "🌱 Cultivo — tu link de acceso"
    msg["From"] = user
    msg["To"] = destinatario

    texto_plano = f"Tu link de acceso al calendario de cultivo:\n\n{url_con_token}"
    texto_html = f"""
    <html><body>
      <h2>🌱 Calendario de Cultivo</h2>
      <p>El servidor está corriendo. Hacé clic para entrar:</p>
      <p><a href="{url_con_token}" style="font-size:1.2em">{url_con_token}</a></p>
      <p style="color:#888;font-size:.85em">
        Este link es válido por {settings.SIMPLE_JWT.get('ACCESS_TOKEN_LIFETIME', timedelta(days=30)).days} días.
      </p>
    </body></html>
    """

    msg.attach(MIMEText(texto_plano, "plain"))
    msg.attach(MIMEText(texto_html, "html"))

    try:
        with smtplib.SMTP(host, port) as smtp:
            smtp.ehlo()
            smtp.starttls()
            smtp.login(user, password)
            smtp.sendmail(user, [destinatario], msg.as_string())
        print(f"[runprod] [OK] Email enviado a {destinatario}")
    except Exception as exc:
        print(f"[runprod] [ERROR] No se pudo enviar el email: {exc}")


class Command(BaseCommand):
    help = "Inicia waitress + ngrok y envía el link de acceso por email."

    def handle(self, *args, **options):
        User = get_user_model()

        # ── 1. Obtener el superusuario ─────────────────────────────────────
        superusuario = User.objects.filter(is_superuser=True).first()
        if not superusuario:
            self.stderr.write(
                self.style.ERROR(
                    "No existe ningún superusuario. "
                    "Creá uno con: python manage.py createsuperuser"
                )
            )
            return

        # ── 2. Configurar ngrok ────────────────────────────────────────────
        authtoken = getattr(settings, "NGROK_AUTHTOKEN", "")
        if authtoken:
            ngrok_conf.get_default().auth_token = authtoken
        else:
            self.stdout.write(
                self.style.WARNING(
                    "NGROK_AUTHTOKEN no configurado — ngrok correrá sin auth (URL efímera)."
                )
            )

        # ── 3. Iniciar waitress en un hilo daemon ──────────────────────────
        hilo_servidor = threading.Thread(
            target=_iniciar_waitress,
            args=(SERVER_PORT,),
            daemon=True,  # se cierra automáticamente cuando el proceso principal termina
        )
        hilo_servidor.start()
        time.sleep(1.5)  # esperar que waitress levante antes de abrir ngrok

        # ── 4. Abrir el túnel ngrok (o fallback a localhost) ───────────────
        self.stdout.write("[runprod] Intentando abrir túnel ngrok ...")
        tunel = None
        url_publica = f"http://localhost:{SERVER_PORT}"
        dominio_estatico = getattr(settings, "NGROK_DOMAIN", "")
        
        try:
            if dominio_estatico:
                tunel = ngrok.connect(SERVER_PORT, "http", domain=dominio_estatico)
            else:
                tunel = ngrok.connect(SERVER_PORT, "http")
            url_publica = tunel.public_url.replace("http://", "https://")
            self.stdout.write(self.style.SUCCESS(f"[runprod] URL pública: {url_publica}"))
        except Exception as e:
            self.stdout.write(self.style.WARNING(f"[runprod] ngrok falló (se requiere authtoken real)."))
            self.stdout.write(self.style.SUCCESS(f"[runprod] Usando URL local de fallback: {url_publica}"))

        # ── 5. Generar JWT ─────────────────────────────────────────────────
        jwt_token = _generar_jwt(superusuario)
        url_con_token = f"{url_publica}/?token={jwt_token}"
        self.stdout.write(f"[runprod] Link de acceso:\n  {url_con_token}")

        # ── 6. Enviar email ────────────────────────────────────────────────
        _enviar_email(url_con_token)

        # ── 7. Esperar hasta Ctrl+C ────────────────────────────────────────
        self.stdout.write(
            self.style.SUCCESS("\n[OK] Servidor en marcha. Presioná Ctrl+C para detener.\n")
        )
        try: 
            while hilo_servidor.is_alive():
                hilo_servidor.join(1.0)
        except KeyboardInterrupt:
            self.stdout.write("\n[runprod] Deteniendo servidor ...")
            if tunel:
                ngrok.disconnect(tunel.public_url)
                ngrok.kill()
                self.stdout.write("[runprod] Túnel ngrok cerrado. ¡Hasta luego!")
            else:
                self.stdout.write("[runprod] Servidor detenido. ¡Hasta luego!")
