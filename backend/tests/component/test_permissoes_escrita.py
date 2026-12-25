import pytest

from riscos.models import Monitoramento, PlanoAcao, Risco
from usuarios.models import Setor

ACAO = {
    "tipo_resposta": "Mitigar",
    "descricao_acao": "Acao",
    "responsavel": "Responsavel",
    "parceiros": "Parceiros",
    "data_inicio": "2026-01-01",
    "data_fim": "2026-02-01",
    "status": "Não iniciada",
    "observacoes": "",
}
MONITORAMENTO = {"resultados": "R", "acoes_futuras": "A", "analise_critica": "C"}


@pytest.fixture
def risco_alheio(risco_basico, setor_secundario):
    return Risco.objects.create(
        setor=setor_secundario,
        objetivo=risco_basico.objetivo,
        macroprocesso=risco_basico.macroprocesso,
        categoria="Operacional",
        evento="E",
        causa="C",
        consequencia="C",
        controles_atuais="C",
        eficacia_controle="Fraco",
        probabilidade=1,
        impacto=1,
        prob_residual=1,
        imp_residual=1,
    )


@pytest.mark.django_db
class TestUnidades:
    @pytest.mark.parametrize("perfil", [None, "usuario_gestor"])
    def test_escrita_bloqueada_e_leitura_publica(self, api_client, setor_oficial, perfil, request):
        if perfil:
            api_client.force_authenticate(request.getfixturevalue(perfil))
        dados = {"nome": "Invasor", "sigla": "X", "sigla_centro": "X"}
        detalhe = f"/api/usuarios/setores/{setor_oficial.pk}/"

        assert api_client.get("/api/usuarios/setores/").status_code == 200
        assert api_client.post("/api/usuarios/setores/", dados).status_code in (401, 403, 405)
        assert api_client.put(detalhe, dados).status_code in (401, 403, 405)
        assert api_client.patch(detalhe, dados).status_code in (401, 403)
        assert api_client.delete(detalhe).status_code in (401, 403, 405)
        setor_oficial.refresh_from_db()
        assert setor_oficial.nome != "Invasor"
        assert not Setor.objects.filter(nome="Invasor").exists()

    def test_superusuario_edita_unidade(self, api_client, setor_oficial, usuario_superuser):
        api_client.force_authenticate(usuario_superuser)
        response = api_client.patch(f"/api/usuarios/setores/{setor_oficial.pk}/", {"nome": "Novo"})
        assert response.status_code == 200
        setor_oficial.refresh_from_db()
        assert setor_oficial.nome == "Novo"


@pytest.mark.django_db
@pytest.mark.parametrize("recurso", ["desafios", "objetivos", "macroprocessos"])
def test_pdi_e_somente_leitura(api_client, usuario_gestor, risco_basico, recurso):
    api_client.force_authenticate(usuario_gestor)
    base = f"/api/riscos/{recurso}/"
    pk = {
        "desafios": risco_basico.objetivo.desafio_id,
        "objetivos": risco_basico.objetivo_id,
        "macroprocessos": risco_basico.macroprocesso_id,
    }[recurso]

    assert api_client.get(base).status_code == 200
    assert api_client.post(base, {}).status_code == 405
    for metodo in (api_client.put, api_client.patch, api_client.delete):
        assert metodo(f"{base}{pk}/").status_code == 405


@pytest.mark.django_db
class TestSetorDoRisco:
    @pytest.mark.parametrize(
        "recurso, model, dados",
        [("acoes", PlanoAcao, ACAO), ("monitoramentos", Monitoramento, MONITORAMENTO)],
    )
    def test_gestor_nao_grava_em_risco_alheio(
        self, api_client, usuario_gestor, risco_basico, risco_alheio, recurso, model, dados
    ):
        api_client.force_authenticate(usuario_gestor)
        base = f"/api/riscos/{recurso}/"

        assert api_client.post(base, {**dados, "risco": str(risco_alheio.uuid)}).status_code == 403
        assert not model.objects.filter(risco=risco_alheio).exists()

        proprio = model.objects.create(risco=risco_basico, **dados)
        detalhe = f"{base}{proprio.pk}/"
        assert api_client.patch(detalhe, {"risco": str(risco_alheio.uuid)}).status_code == 403
        proprio.refresh_from_db()
        assert proprio.risco == risco_basico
        assert api_client.patch(detalhe, dados).status_code == 200

    def test_gestor_nao_move_risco_para_setor_alheio(
        self, api_client, usuario_gestor, risco_basico, setor_secundario
    ):
        api_client.force_authenticate(usuario_gestor)
        response = api_client.patch(
            f"/api/riscos/planos/{risco_basico.uuid}/", {"setor": setor_secundario.pk}
        )
        assert response.status_code == 403
        assert response.data["erro"]
        setor_original = risco_basico.setor_id
        risco_basico.refresh_from_db()
        assert risco_basico.setor_id == setor_original


@pytest.mark.django_db
class TestVinculoComSetor:
    def test_gestor_adm_so_gerencia_a_propria_equipe(
        self, api_client, usuario_gestor, usuario_outro_setor, setor_oficial
    ):
        usuario_outro_setor.cargo = "gestor_adm"
        usuario_outro_setor.save()
        api_client.force_authenticate(usuario_outro_setor)
        base = f"/api/usuarios/setores/{setor_oficial.pk}"

        response = api_client.post(f"{base}/adicionar_membro/", {"siape": usuario_outro_setor.siape})
        assert response.status_code == 403
        response = api_client.post(f"{base}/remover_membro/", {"usuario_id": usuario_gestor.pk})
        assert response.status_code == 403
        assert list(setor_oficial.usuarios.all()) == [usuario_gestor]

    def test_gestor_nao_troca_o_proprio_setor(self, api_client, usuario_gestor, setor_secundario):
        api_client.force_authenticate(usuario_gestor)
        response = api_client.patch("/api/usuarios/me/", {"id_setores": [setor_secundario.pk]})
        assert response.status_code == 400
        assert not usuario_gestor.setores.filter(pk=setor_secundario.pk).exists()
