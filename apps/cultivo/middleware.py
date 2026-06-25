from django.contrib.auth import login
from django.http import HttpResponseForbidden
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import AuthenticationFailed, InvalidToken


class URLTokenMiddleware:
    """
    Lee el parametro ?token= de la URL y, si es valido, inicia sesion en Django.
    Esto permite navegar entre pantallas sin volver a incluir el token en la URL.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        token = request.GET.get("token")

        if token:
            jwt_auth = JWTAuthentication()
            try:
                validated_token = jwt_auth.get_validated_token(token)
                user = jwt_auth.get_user(validated_token)

                if user and user.is_active and request.user != user:
                    login(request, user)
            except (AuthenticationFailed, InvalidToken):
                return HttpResponseForbidden(
                    "Error 403: El token provisto es invalido o ha expirado."
                )

        return self.get_response(request)
