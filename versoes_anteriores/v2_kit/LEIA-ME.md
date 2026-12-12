# Kit: parada de emergência da robô Marta

Pequi Mecânico · frente de hardware · versão 1.0 · 28/11/2026 · rascunho para discussão no núcleo

## Arquivos

| Arquivo | O que é |
|---|---|
| 01_Relatorio_Tecnico_Estop_Marta (.docx e .pdf) | Relatório técnico: contexto, requisitos, normas, arquitetura, circuito de selo, estágio de potência, firmware, inconsistências, plano de testes e referências |
| 02_Apostila_Estop_Marta (.docx e .pdf) | Material de estudo em 8 módulos, com 10 exercícios, gabarito e glossário |
| 03_Lista_Componentes_Estop_Marta.xlsx | Componentes compatíveis com a Marta, dimensionamento por fórmulas (edite as células azuis), proposta de pinos da Teensy e fontes |
| 04_Apresentacao_Estop_Marta (.pptx e .pdf) | 12 slides para a reunião do núcleo, com notas do apresentador |
| 05_Explicador_Interativo_Estop_Marta.html | Abra no navegador: modos de parada, simulador do selo e conta de corrente |
| figuras/ | Diagramas usados nos documentos |

## Base

- Artigo da LARC 2023 sobre a eletrônica da Marta (Bordado et al.)
- Documentação técnica do Servo Controller (27/03/2026)
- Issues #17 e #18 do repositório HumanoidPequi/marta_hardware
- e-Manual ROBOTIS do MX-28 e do MX-28(2.0); páginas da TI (LM5069, TPS2663, INA226, TXS0104E); PJRC (Teensy 4.0); fabricantes que citam a IEC 60204-1 e a ISO 13850

## Antes de usar

- Os pinos 3, 4, 5, 6 e 10 da Teensy são propostas: estão livres no esquemático do resumo, mas precisam ser confirmados.
- Os servos rodam a 15,5 V segundo o artigo, acima dos 14,8 V do e-Manual; o stall de 1,7 A é referência, não medição.
- Nenhum preço foi inventado: a planilha deixa [cotar] até alguém preencher.
- O circuito de selo é uma base de testes, sem certificação de segurança.
