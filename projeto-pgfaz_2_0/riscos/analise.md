# Etapa 2 — Análise qualitativa dos riscos

Esta avaliação inicial considera probabilidade e impacto em termos qualitativos. Não há histórico de incidentes, dados de uso ou critérios corporativos de tolerância no repositório; as classificações são hipóteses para revisão com a equipe.

| ID | Probabilidade | Impacto | Prioridade inicial | Impactos possíveis | Fatores condicionantes |
|---|---|---|---|---|---|
| R1 | Média | Alto | Alta | Retrabalho, formulário inutilizável, atraso no atendimento e informação no local errado. | Geometria/rotação das páginas, variedade de modelos, precisão de clique e conferência visual. |
| R2 | Média | Alto | Alta | Uso de instrução ou formulário inadequado, rejeição do documento e retrabalho. | Governança de versões, frequência de atualização, responsável por aprovar modelos e rastreabilidade. |
| R3 | Baixa a média | Muito alto | Alta | Exposição de dados pessoais, dano às pessoas atendidas e consequências administrativas/reputacionais. | Controles de acesso, local de salvamento, compartilhamento, retenção e orientação aos usuários. |
| R4 | Média | Alto | Alta | Dados incorretos no formulário ou bloqueio de atendimento válido. | Cobertura de casos, qualidade da implementação e revisão após mudanças de regra. |
| R5 | Média | Médio a alto | Média/alta | Indisponibilidade em estações de trabalho e atraso operacional. | Configuração das máquinas, dependências empacotadas, permissões e fidelidade das instruções de distribuição. |
| R6 | Baixa a média | Alto | Média/alta | Perda de trabalho, arquivo incompleto e repetição do preenchimento. | Espaço em disco, permissões, encerramento inesperado e tratamento de erros. |
| R7 | Média | Médio | Média | Seleção errada, demora, adoção baixa ou contorno manual sem conferência. | Treinamento, clareza da interface, rotatividade e disponibilidade de suporte. |
| R8 | Média | Alto | Alta | Defeitos não identificados antes da distribuição e repetidos em vários atendimentos. | Existência de testes por modelo, revisão de alterações e verificação em ambiente-alvo. |

## Leitura da análise

R1, R2, R3, R4 e R8 merecem atenção prioritária: podem afetar a correção do documento, dados pessoais ou a confiabilidade do uso. R5 e R6 podem impedir a operação ou exigir repetição do trabalho. R7 pode ampliar a probabilidade e o impacto dos demais riscos. As classificações devem ser recalibradas com evidências de uso, volume de atendimentos, controles existentes e critérios de impacto da organização.
