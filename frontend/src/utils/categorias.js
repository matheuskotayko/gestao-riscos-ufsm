/**
 * Ordem canônica das categorias de risco do SIGR.
 *
 * ATENÇÃO — fonte de verdade no backend:
 *   backend/riscos/views.py → RiscoViewSet.CATEGORY_ORDER
 *
 * Se uma categoria for adicionada, removida ou renomeada, atualize
 * AMBOS os arquivos para mantê-los sincronizados.
 */
export const CATEGORY_ORDER = [
  'Operacional',
  'Estratégico',
  'Integridade',
  'Imagem',
  'Financeiro',
];

// Na mesma ordem de CATEGORY_ORDER
export const CATEGORY_COLORS = ['#003366', '#1a4b8c', '#4a7ab5', '#7ba7d7', '#a0c4e8'];

// Fatias do gráfico de rosca, proporcionais à quantidade de riscos de cada categoria
export function gradienteCategorias(quantidades) {
  const total = quantidades.reduce((soma, quantidade) => soma + quantidade, 0);
  if (!total) return '#e2e8f0';

  let inicio = 0;
  const fatias = quantidades.map((quantidade, idx) => {
    const fim = inicio + (quantidade / total) * 100;
    const fatia = `${CATEGORY_COLORS[idx]} ${inicio}% ${fim}%`;
    inicio = fim;
    return fatia;
  });
  return `conic-gradient(${fatias.join(', ')})`;
}
