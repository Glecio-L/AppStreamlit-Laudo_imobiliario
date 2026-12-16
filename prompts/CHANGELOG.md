# Histórico de Versões dos Prompts

## `v1.txt` (Baseline)
- Prompt inicial direto pedindo identificação do cômodo, avaliação dos elementos principais e classificação (`Bom`, `Regular`, `Ruim`, `Nao observavel`).
- **Limitação observada:** o modelo tendia a inferir ou assumir bom estado para itens fora de enquadramento (ex.: elétrica ou hidráulica não visíveis na foto) e produzia descrições genéricas sem citar evidência visual concreta.

## `v2.txt` (Atual — Padrão)
Principais mudanças em relação à `v1`:
1. **Regra explícita anti-alucinação:** proíbe inventar defeitos, medidas ou condições fora da imagem.
2. **Uso obrigatório de `Nao observavel`:** força o modelo a marcar itens fora de quadro como `"Nao observavel"` e registrá-los em `itens_nao_observaveis`.
3. **Evidência visual obrigatória (`evidencia_visual`):** exige citação de detalhe visível na foto para justificar cada status.
4. **Cobertura completa das 6 categorias:** garante checklist padronizado em todas as execuções.
5. **Critério objetivo para `estado_geral`:** define regras claras para diferenciar `Bom`, `Regular` e `Ruim`.
