from datetime import timedelta

from django.utils import timezone
from rest_framework.authentication import TokenAuthentication
from rest_framework.authtoken.models import Token
from rest_framework.exceptions import AuthenticationFailed

VALIDADE_TOKEN = timedelta(hours=12)


class TokenComValidade(TokenAuthentication):
    """Token do DRF que deixa de valer 12 horas após o último login."""

    def authenticate_credentials(self, key):
        usuario, token = super().authenticate_credentials(key)
        if token.created < timezone.now() - VALIDADE_TOKEN:
            token.delete()
            raise AuthenticationFailed('Sessão expirada. Faça login novamente.')
        return usuario, token


def emitir_token(usuario):
    """Renova o token ainda válido do usuário ou cria um novo."""
    agora = timezone.now()
    Token.objects.filter(user=usuario, created__lt=agora - VALIDADE_TOKEN).delete()
    token, _ = Token.objects.get_or_create(user=usuario)
    Token.objects.filter(pk=token.pk).update(created=agora)
    return token.key
