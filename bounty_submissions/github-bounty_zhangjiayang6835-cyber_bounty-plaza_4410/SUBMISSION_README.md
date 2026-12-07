# Submissão: Correção de AXI Burst Chunk Boundary e QoS Grant Mask

## O que foi implementado

1. **Correção do bug VEC-14-EXACT-CEILING-BOUNDARY**: A função `arbitrate_axi_beat_frames` agora permite que o comprimento do frame seja exatamente igual ao `frame_ceiling`.
2. **Alinhamento da máscara de carry do QoS Grant**: A função `get_qos_grant_carry_mask` retorna uma máscara de 64 bits.
3. **Alinhamento do vetor de perigo do AWID**: A função `get_awid_hazard_vector` retorna um vetor de 64 bits.
4. **Verificação de starvation**: A função `check_starvation_free` executa os 24 vetores de teste.

## Como rodar os testes

```bash
pytest test_solution.py
```

## Como submeter o PR

1. Clone o repositório.
2. Aplique as mudanças em `solution.py`.
3. Rode os testes para garantir que tudo passa.
4. Crie um novo branch e faça o commit das mudanças.
5. Abra um PR no repositório original.
