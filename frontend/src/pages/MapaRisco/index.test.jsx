import { render, screen } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import { gradienteCategorias } from '../../utils/categorias';
import MapaRisco from './index';

vi.mock('react-router-dom', () => ({ useNavigate: () => vi.fn() }));
vi.mock('../../components/Sidebar', () => ({ default: () => null }));
vi.mock('../../components/ThemeToggle', () => ({ default: () => null }));
vi.mock('../../context/FeedbackContext', () => ({ useFeedback: () => ({ showFeedback: vi.fn() }) }));
vi.mock('../../services/api', () => ({
  default: {
    get: vi.fn((url) => Promise.resolve({
      data: url.includes('mapa-analytics')
        ? { total_riscos: 1, matriz_residual: [{ probabilidade: 2, impacto: 5, quantidade: 1 }] }
        : [],
    })),
  },
}));

describe('MapaRisco', () => {
  it('posiciona o risco conforme os eixos: probabilidade na vertical, impacto na horizontal', async () => {
    const { container } = render(<MapaRisco />);
    const celula = (await screen.findByText('1 RM')).closest('.map-cell');
    const linhas = [...container.querySelectorAll('.matrix-row')];
    const linha = celula.closest('.matrix-row');

    // As linhas vão de 5 (topo) a 1; as colunas, de 1 a 5
    expect(5 - linhas.indexOf(linha)).toBe(2);
    expect([...linha.children].indexOf(celula) + 1).toBe(5);
  });

  it('desenha a rosca proporcional às categorias', () => {
    expect(gradienteCategorias([1, 3, 0, 0, 0])).toContain('#003366 0% 25%, #1a4b8c 25% 100%');
    expect(gradienteCategorias([0, 0, 0, 0, 0])).not.toContain('conic');
  });
});
