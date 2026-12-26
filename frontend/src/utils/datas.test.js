import { describe, expect, it } from 'vitest';
import { dataLocalISO, formatarData } from './datas';

describe('datas', () => {
  it('mostra o mesmo dia recebido da API', () => {
    expect(formatarData('2026-05-10')).toBe('10/05/2026');
    expect(formatarData(null)).toBeNull();
  });

  it('usa o dia local mesmo no fim da noite', () => {
    expect(dataLocalISO(new Date(2026, 4, 10, 23, 30))).toBe('2026-05-10');
  });
});
