# Kit do e-stop da Marta, v3.1 (11/12/2026)

## O que tem aqui
- `06_Reavaliacao_v3.1_Estop_Marta.pdf` / `.docx`: documento principal. Inclui a pesquisa, as correntes, a chave, o cogumelo, a parada em movimento e o plano de testes. Na v3.1 entram também os esquemáticos das fases 1 e 2 (Anexo A) e o histórico das cinco revisões (Anexo B).
- `07_Comparativo_e_Fontes_v3.1.xlsx`: comparativo das chaves, correntes simuladas com colunas para a medição e 40 fontes. Na aba Requisitos, o fusível, o ajuste e a folga do step-down e o shunt do INA226 são entradas; o trilho estimado, o teto de stall e o fundo de escala são calculados por fórmula.
- `esquematicos/`: scripts `fase1.py` e `fase2.py` (Python 3 com schemdraw) e as imagens geradas.
- `simulacoes/`: scripts em Python 3 (numpy e matplotlib), com resultados em JSON e figuras.
  - `sim_v3.py`: correntes, daisy-chain, chave e queda.
  - `sim_pmos_transiente.py`: chave MOSFET simulada no tempo.
  - `sim_v31_extra.py`: dropout do step-down, fusível e INA226.
- `versoes_anteriores/`: a v3 do mesmo dia e o kit v2 de 28/11, sem alterações.

## O que a v3.1 muda em relação à v3
1. **Trilho:** é provável que o step-down esteja em dropout. Com uma folga mínima de 3 V, como a do módulo anunciado, o trilho fica perto de 13,8 V com a bateria cheia. Meça antes de mudar algo.
2. **Fusível de 10 A:** a curva do ATO mostra que ele pode abrir quando a Marta levanta do chão; andando, não.
3. **Fase 1 desenhada:** o RESET só alimenta a bobina do K1, e o K2 só liga pelo contato do K1. Foram acrescentados o jumper J1, para gravar a Teensy sem cortar, e a proteção reversa do LED do opto.
4. **Fase 2 desenhada e simulada no tempo:** o resistor de descarga do soft-start vai para VIN, não para o terra. Ligado ao terra, ele anula o soft-start.
5. **Dois cogumelos em série:** um nas costas e um pendente, como pedido na reunião de 28/11.
6. **Humanoides comerciais:** o botão os põe em amortecimento ou em torque zero. A v3.1 propõe um modo amortecido por software para testes, que não substitui o e-stop.
7. **INA226:** shunt de 2 mΩ, com fundo de escala de ~41 A.

## Limitações
- Os áudios de 05/12 não foram transcritos.
- O TCC de 2023 do ITA sobre a PCMB, o artigo pago sobre o consumo do DARwIn-OP e o texto integral das normas IEC 60204-1 e ISO 13850 não foram lidos.
- Os esquemáticos são de estudo e servem para discussão no núcleo; não são desenho de fabricação.
- Todo número marcado como premissa ou "verificar" depende de medição na Marta.
