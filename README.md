# 🌱 Calendario de Cultivo

Sistema web con **Django** y **Django Rest Framework (DRF)** para llevar un registro y planificación minuciosa de tareas de cultivo (genéticas, lotes, plantas y eventos). 

Este proyecto está diseñado especialmente para ser ejecutado de forma local (ej: en una PC o Raspberry Pi en tu hogar o recinto de cultivo) y poder ser accedido desde el exterior de forma segura mediante un **túnel ngrok** y autenticación **JWT** (enviada automáticamente al e-mail del administrador sin necesidad de exponer un portal de login tradicional).

## 🚀 Características principales

- **Gestión de Cultivo**: Creación y organización de **Genéticas**, **Grupos de Lotes**, **Lotes** y **Plantas** individuales.
- **Calendario de Eventos**: Planificación de eventos futuros con cálculo automático de días julianos (`dia_juliano`).
- **Registro de Tareas**: Seguimiento de tareas ejecutadas o programadas, conectadas al calendario de forma automática (al completar una tarea, se actualiza el estado del evento del calendario).
- **Servidor y Acceso Automático (`runprod`)**: Un comando único que levanta el servidor (Waitress / Gunicorn), abre un túnel de `ngrok`, genera un token de seguridad que vence en 30 días, y te envía el link directo de acceso a tu correo electrónico.

## 🛠 Stack Tecnológico

- **Backend**: Python 3.11, Django 5.x, Django Rest Framework.
- **Base de Datos**: SQLite (almacenado localmente en la carpeta `db/`).
- **Servidor Local**: Waitress (optimizado para Windows).
- **Conectividad Externa**: pyngrok.
- **Autenticación**: djangorestframework-simplejwt.
- **Distribución**: Soporte para Docker y PyInstaller (`cultivo.spec`).

---

## 💻 Instalación para Desarrollo

### 1. Prerrequisitos

- **Python 3.11+**
- Cuenta gratuita en [ngrok](https://ngrok.com/) y obtener tu Authtoken.
- Una cuenta de e-mail (Ej. Gmail con Contraseñas de aplicación habilitadas) para recibir el enlace de login.

### 2. Clonar y configurar

```bash
git clone <tu-repositorio>
cd cultivo

# 1. Crear el entorno virtual
python -m venv .venv

# 2. Activar entorno virtual
# En Windows:
.\.venv\Scripts\activate
# En Linux/Mac:
source .venv/bin/activate

# 3. Instalar dependencias
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

### 3. Configurar Entorno (`.env`)

Copia el archivo base y configúralo con tus credenciales:

```bash
cp .env.example .env
```
Abre `.env` en tu editor de código y completa:
- `SECRET_KEY` (Obligatorio)
- `NGROK_AUTHTOKEN` (Tu token desde el panel de ngrok)
- Opciones de correo (SMTP) si deseas que se envíe el acceso por e-mail:
  - `EMAIL_HOST_USER`
  - `EMAIL_HOST_PASSWORD` (Usa un [App Password](https://support.google.com/accounts/answer/185833?hl=es) en Gmail, no tu contraseña real)
  - `EMAIL_DESTINATARIO`

### 4. Base de Datos y Migraciones

El proyecto usa una base de datos local SQLite. Para prepararla, aplica las migraciones y crea un usuario administrador:

```bash
# Aplica la estructura a la base de datos
python manage.py migrate

# (Opcional) Carga las categorías por defecto para las tareas y eventos
python manage.py loaddata apps/tareas/fixtures/task_categories.json
python manage.py loaddata apps/calendario/fixtures/schedule_categories.json

# ¡IMPORTANTE! Crea el superusuario para poder ingresar a la aplicación y al panel admin
python manage.py createsuperuser
```

---

## 🏃 Ejecución del Proyecto

### Modo Desarrollo Clásico

Ideal si sólo vas a programar en la aplicación y probarla en la misma computadora:
```bash
python manage.py runserver
```
Visita `http://localhost:8000/`.


### Modo Producción Local (`runprod`)

Ideal para el uso en el día a día. Inicia el servidor, abre un túnel ngrok y manda la URL de acceso a tu e-mail:
```bash
python manage.py runprod
```
La terminal se quedará ejecutando y te mostrará la **URL Pública**. Recibirás un correo electrónico con el link de acceso a la plataforma (con el Token JWT embebido para autorizar tu inicio de sesión de forma segura).

---

## 🧪 Testing

Para correr las pruebas automáticas del sistema (asegurando el funcionamiento del cálculo del día juliano y la propagación de estados):

```bash
pytest
```

---

## 📦 Despliegue Avanzado

### Opción 1: Docker

Puedes empaquetar todo el sistema utilizando Docker Compose. La base de datos persistirá en la carpeta `/db` enlazada como un volumen.

```bash
docker-compose up -d --build
```

### Opción 2: Archivo Ejecutable (PyInstaller)

Para crear un ejecutable `.exe` standalone en Windows (sin requerir instalación de Python previa en el equipo destino):

```bash
pyinstaller cultivo.spec
```
El archivo de ejecución quedará alojado dentro del directorio `/dist`.
