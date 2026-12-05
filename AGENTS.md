# AGENTS.md — TJR 2026 (Horus IFPB)

Diretrizes do projeto para qualquer agente atuando no código do robô seguidor de linha LEGO EV3 (`MicroPython` + `ev3dev2`) para o Torneio Juvenil de Robótica (TJR — Resgate no Plano e Resgate de Alto Risco).

## Arquitetura e Hardware

- `main.py`: laço principal, PID de dois sensores, curvas de 90°, gatilho de entrega (`soltar()`) e pausa/telemetria.
- `moves.py`: manobras bloqueantes (`desvio`, `desvio_por_grau`, `pegar`, `soltar`, `estabilizar`, `resgate`).
- `log.py`: buffer circular em memória e gravação de `log.csv`.
- **Portas**: `motor_e` (`OUTPUT_B`), `motor_d` (`OUTPUT_C`), `garra` (`OUTPUT_D`), `ir_e` (`INPUT_1`), `ultrassonico` (`INPUT_2`), `ir_d` (`INPUT_3`), `red` (`INPUT_4`).

## Regras Estritas de Alteração no Código

1. **Manter o estilo atual**: respeitar nomes, estrutura simples e estilo direto já usados em `main.py` e `moves.py`.
2. **Não reescrever o código todo**: melhorar apenas o que já existe.
3. **Proibido criar variáveis ou constantes novas**: reaproveitar apenas variáveis já existentes (`kp`, `kd`, `ki`, `vel`, `k_d`, `erro`, `erro_anterior`, `integral`, `tempo_correcao`, `n_volta`, `ramo`, `distancia`, `distancia2`, `e`, `d`, etc.) ou ajustes numéricos inline.
4. **Mudanças pequenas e isoladas**: propor e aplicar alterações pontuais para testar uma de cada vez na pista.
5. **Não remover comportamentos que já funcionam**: preservar modalidades, pausa (`btn.down`), desvio de obstáculo, captura de lata, entrega e resgate.

## Skills dos Agentes Especialistas (`.agents/skills/`)

- `especialista-micropython`: otimização de CPU, I/O `sysfs` e latência de laço no EV3.
- `pesquisador-seguidor`: pesquisa de técnicas comprovadas de EV3/MicroPython/PID/Seguidor de linha na internet.
- `especialista-controle`: sintonia PID, suavidade de movimento e acoplamento de velocidade.
- `especialista-manobras`: curvas de 90°, timeouts de busca e recuperação/alinhamento.
- `revisor-final-tjr`: validação final das mudanças frente às arenas e regras da TJR.
