from io import BytesIO

import pytest
from openpyxl import load_workbook

BASE = "/api/riscos"


@pytest.fixture
def gestor(api_client, usuario_gestor):
    api_client.force_authenticate(usuario_gestor)
    return api_client


@pytest.mark.django_db
class TestEntradasInvalidas:
    @pytest.mark.parametrize("url", [
        "planos/?setor=abc", "planos/?data_inicio=xx", "acoes/?risco=abc", "monitoramentos/?risco=abc",
    ])
    def test_filtro_invalido_retorna_400(self, gestor, url):
        assert gestor.get(f"{BASE}/{url}").status_code == 400

    def test_criar_risco_com_setor_invalido_retorna_400(self, gestor):
        assert gestor.post(f"{BASE}/planos/", {"setor": "abc"}).status_code == 400

    def test_prazo_e_progresso_sao_validados(self, gestor, risco_com_plano):
        url = f"{BASE}/acoes/{risco_com_plano.planos_acao.get().pk}/"
        assert gestor.patch(url, {"data_fim": "2020-01-01"}).status_code == 400
        assert gestor.patch(url, {"progresso": 999}).status_code == 400
        assert gestor.patch(url, {"data_fim": "2026-04-01", "progresso": 60}).status_code == 200


@pytest.mark.django_db
class TestExportacoesComTextoLivre:
    def test_excel_nao_executa_formula_nem_quebra(self, gestor, risco_basico):
        risco_basico.evento = '=HYPERLINK("http://x")'
        risco_basico.causa = "colado\x0bdo Word"
        risco_basico.save()
        for url in ("planos/exportar-excel/", f"planos/{risco_basico.uuid}/exportar-excel/"):
            resposta = gestor.get(f"{BASE}/{url}")
            assert resposta.status_code == 200
            celulas = [c for linha in load_workbook(BytesIO(resposta.content)).active for c in linha]
            assert not [c for c in celulas if c.data_type == "f"]
            assert {'=HYPERLINK("http://x")', "coladodo Word"} <= {c.value for c in celulas}

    def test_pdf_aceita_texto_longo(self, gestor, risco_basico):
        risco_basico.evento = "palavra " * 5000
        risco_basico.save()
        assert gestor.get(f"{BASE}/planos/{risco_basico.uuid}/exportar-pdf/").status_code == 200
