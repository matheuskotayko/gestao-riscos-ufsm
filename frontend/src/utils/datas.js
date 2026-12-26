// Datas da API vêm como "AAAA-MM-DD". Sem a hora, o JavaScript as lê em UTC
// e, no fuso do Brasil, mostra o dia anterior.
export function parseData(data) {
  return new Date(`${data}T00:00:00`);
}

export function formatarData(data) {
  return data ? parseData(data).toLocaleDateString('pt-BR') : null;
}

// Data local em "AAAA-MM-DD" (toISOString usaria UTC e, à noite, daria o dia seguinte)
export function dataLocalISO(data = new Date()) {
  return data.toLocaleDateString('sv-SE');
}
