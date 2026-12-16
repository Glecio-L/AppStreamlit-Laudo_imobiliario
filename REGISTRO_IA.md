# Registro do Uso de Assistentes de IA

Registro transparente do uso de inteligência artificial no desenvolvimento deste projeto acadêmico.

| Data | Etapa | Ferramenta / Assistente | Objetivo do uso | O que foi revisado / validado |
|---|---|---|---|---|
| 13/12/2026 | Arquitetura e estrutura | Assistente de IA (Antigravity / Gemini) | Organização das pastas conforme especificação da disciplina (`src/`, `app/`, `prompts/`, `dados/exemplos/`, `avaliacao/`). | Conferência dos arquivos criados e separação entre lógica (`src/`) e interface (`app/`). |
| 13/12/2026 | Lógica multimodal e schemas | Assistente de IA (Antigravity / Gemini) | Implementação do cliente Groq (`meta-llama/llama-4-scout-17b-16e-instruct`), esquemas Pydantic e `json_schema` estrito. | Verificação da documentação da API Groq para envio de imagens em base64 e validação dos schemas com script de avaliação. |
| 13/12/2026 | Engenharia de prompt (`v1` e `v2`) | Assistente de IA (Antigravity / Gemini) | Criação de prompts versionados com regras anti-alucinação (`Nao observavel`) e documentação em `prompts/CHANGELOG.md`. | Revisão dos critérios técnicos de vistoria imobiliária e consistência com o schema JSON. |
| 13/12/2026 | Interface e avaliação | Assistente de IA (Antigravity / Gemini) | Criação da interface Streamlit (`app/streamlit_app.py`), casos de exemplo sintéticos e script `avaliacao/avaliar.py`. | Execução local do script de avaliação offline e verificação da interface Streamlit. |

## Observações do aluno
Foi substituido o modelo que a IA sugeriu do groq, pois atualmente o modelo multimodal ativo é o qwen/qwen3.8-27b.
