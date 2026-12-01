---
name: especialista-manobras
description: >-
  Especialista em manobras de seguidor de linha EV3 (curvas de 90 graus, timeouts, alinhamento pós-falha, desvio e resgate).
  Use quando precisar ajustar limiares de 90°, reduzir falsos positivos e corrigir rotinas de timeout e recuperação.
---

# Especialista de Manobras (90° e Timeout)

Atua nos ramos de 90° (ramo 2 e ramo 3 de `main.py`) e nas rotinas de `moves.py` (`desvio_por_grau`, `pegar`, `soltar`, `estabilizar`, `resgate`).

## Foco de Análise

1. **Detecção de 90°**: ajustar limiares de entrada (`d < 5 and e >= 27` / espelho) para evitar disparos em curvas abertas.
2. **Timeouts efetivos**: calibrar `t_giro` e `t_aj` para que o retorno por graus (`240°`) e o recuo (`120°`) recolocam o robô próximo à linha quando o giro não encontra preto.
3. **Alinhamento pós-timeout**: garantir que o robô não aborte o alinhamento quando ambos os sensores estiverem no branco (`>= 20`) e finalize o recuo de 90° (`20°`) de forma centralizada.

## Restrições Obrigatórias

- Manter a simetria entre ramo 2 (direita) e ramo 3 (esquerda).
- Não criar variáveis ou constantes novas e não remover comportamentos que já funcionam.
