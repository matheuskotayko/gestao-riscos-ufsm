from datetime import timedelta

import pytest
from django.core.management import CommandError, call_command
from django.utils import timezone
from rest_framework.authtoken.models import Token

from usuarios.models import CodigoRecuperacao, Usuario

LOGIN = "/api/usuarios/login/"
ME = "/api/usuarios/me/"
NOVA = "outra_senha_forte_9"


@pytest.fixture
def sessao(api_client, usuario_gestor):
    # sessao real, com token no cabecalho, para exercitar a autenticacao de ponta a ponta
    credenciais = {"siape": usuario_gestor.siape, "senha": "senha_original"}
    token = api_client.post(LOGIN, credenciais).data["token"]
    api_client.credentials(HTTP_AUTHORIZATION=f"Token {token}")
    return api_client


@pytest.mark.django_db
class TestSessao:
    def test_login_e_limitado_por_conta(self, api_client, usuario_gestor, usuario_outro_setor):
        errado = {"siape": usuario_gestor.siape, "senha": "errada"}
        assert [api_client.post(LOGIN, errado).status_code for _ in range(11)] == [400] * 10 + [429]
        outro = {"siape": usuario_outro_setor.siape, "senha": "senha_outro"}
        assert api_client.post(LOGIN, outro).status_code == 200

    def test_token_expira_e_novo_login_renova(self, sessao, usuario_gestor):
        assert sessao.get(ME).status_code == 200
        antigo = Token.objects.get(user=usuario_gestor).key
        Token.objects.update(created=timezone.now() - timedelta(hours=13))
        assert sessao.get(ME).status_code == 401

        sessao.credentials()
        credenciais = {"siape": usuario_gestor.siape, "senha": "senha_original"}
        assert sessao.post(LOGIN, credenciais).data["token"] != antigo

    def test_logout_invalida_token(self, sessao):
        assert sessao.post("/api/usuarios/logout/").status_code == 204
        assert sessao.get(ME).status_code == 401

    def test_recuperar_senha_encerra_sessoes_e_recusa_senha_fraca(self, sessao, usuario_gestor):
        CodigoRecuperacao.objects.create(email=usuario_gestor.email, codigo="123456")
        dados = {"email": usuario_gestor.email, "codigo": "123456"}
        url = "/api/usuarios/recuperar-senha/redefinir/"

        fraca = sessao.post(url, {**dados, "nova_senha": "12345678", "confirmacao_senha": "12345678"})
        assert fraca.status_code == 400
        assert sessao.get(ME).status_code == 200

        forte = sessao.post(url, {**dados, "nova_senha": NOVA, "confirmacao_senha": NOVA})
        assert forte.status_code == 200
        assert sessao.get(ME).status_code == 401


@pytest.mark.django_db
class TestPerfil:
    def test_trocar_email_exige_senha_atual(self, sessao, usuario_gestor):
        assert sessao.patch(ME, {"email": "novo@ufsm.br"}).status_code == 400
        errada = {"email": "novo@ufsm.br", "senha_atual": "errada"}
        assert sessao.patch(ME, errada).status_code == 400
        assert sessao.patch(ME, {"email": usuario_gestor.email}).status_code == 200
        certa = {"email": "novo@ufsm.br", "senha_atual": "senha_original"}
        assert sessao.patch(ME, certa).status_code == 200

    def test_trocar_senha_troca_o_token(self, sessao):
        dados = {"senha_atual": "senha_original", "nova_senha": NOVA, "confirmacao_senha": NOVA}
        resposta = sessao.patch(ME, dados)
        assert resposta.status_code == 200
        assert sessao.get(ME).status_code == 401
        sessao.credentials(HTTP_AUTHORIZATION=f"Token {resposta.data['token']}")
        assert sessao.get(ME).status_code == 200


@pytest.mark.django_db
def test_admin_desbloqueia_usuario_ao_devolver_setor(api_client, usuario_superuser, usuario_gestor, setor_oficial):
    usuario_gestor.setores.clear()
    usuario_gestor.sem_equipe_desde = timezone.now() - timedelta(days=10)
    usuario_gestor.save()
    api_client.force_authenticate(usuario_superuser)
    url = f"/api/usuarios/gestores/{usuario_gestor.uuid}/"

    api_client.patch(url, {"id_setores": [setor_oficial.pk]}, format="json")
    assert Usuario.objects.get(pk=usuario_gestor.pk).is_active is True

    api_client.patch(url, {"id_setores": []}, format="json")
    assert Usuario.objects.get(pk=usuario_gestor.pk).sem_equipe_desde is not None


@pytest.mark.django_db
def test_admin_encontra_e_reativa_unidade_desativada(api_client, usuario_superuser, setor_oficial):
    api_client.force_authenticate(usuario_superuser)
    base = "/api/usuarios/setores"
    api_client.post(f"{base}/{setor_oficial.pk}/desativar/")

    def ids(**filtros):
        resposta = api_client.get(f"{base}/admin/", {"search": setor_oficial.nome, **filtros})
        return [unidade["id"] for unidade in resposta.data["results"]]

    assert setor_oficial.pk not in ids()
    assert setor_oficial.pk in ids(incluir_inativas="true")
    assert api_client.post(f"{base}/{setor_oficial.pk}/desativar/").data["ativo"] is True
    assert api_client.patch(f"{base}/abc/", {}).status_code == 404


@pytest.mark.django_db
def test_seed_de_demonstracao_nao_roda_em_producao(settings, monkeypatch, usuario_gestor):
    settings.DEBUG = False
    monkeypatch.delenv("SEED_DEMO", raising=False)
    with pytest.raises(CommandError):
        call_command("seed_apresentacao")
    assert Usuario.objects.filter(pk=usuario_gestor.pk).exists()
