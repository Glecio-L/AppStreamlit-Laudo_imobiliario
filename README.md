# 🏠 Gerador de Laudo Imobiliário Multimodal

Aplicação acadêmica multimodal que analisa **fotos de cômodos de imóveis** (1 a 3 imagens por análise) e gera um **laudo de vistoria com checklist estruturado** utilizando modelos de visão gratuitos da API do **Groq** (`qwen/qwen3.8-27b`).

---

## 📁 Estrutura do Projeto

```text
projeto-multimodal/
├── README.md
├── REGISTRO_IA.md
├── .env.example
├── requirements.txt
├── app/
│   └── streamlit_app.py       # Interface Streamlit (apenas orquestra src/)
├── src/
│   ├── config.py              # Carregamento de .env e configurações
│   ├── contexto.py            # Critérios técnicos e contexto de vistoria
│   ├── groq_client.py         # Cliente multimodal Groq + preparo de imagens
│   ├── prompts.py             # Leitor e montador dos prompts versionados
│   ├── report.py              # Exportação do laudo em Markdown e JSON
│   └── schemas.py             # Modelos Pydantic e JSON Schema estrito
├── prompts/
│   ├── CHANGELOG.md           # Evolução entre v1 e v2
│   ├── v1.txt                 # Prompt baseline
│   └── v2.txt                 # Prompt com regras anti-alucinação
├── dados/
│   └── exemplos/              # Imagens geradas via Nano Banana para teste (sem dados pessoais)
└── avaliacao/
    ├── casos_teste.json       # Entradas e respostas esperadas
    └── avaliar.py             # Script de avaliação offline e live (--live)
```

---

## ⚙️ Como Instalar e Rodar do Zero

### 1. Pré-requisitos
- [Git](https://git-scm.com/) instalado para clonar o repositório
- Python **3.10+** (testado em Python 3.12)
- Uma conta gratuita no [Groq Console](https://console.groq.com/keys) para gerar sua `GROQ_API_KEY`.

### 2. Clonar o repositório
```bash
git clone https://github.com/Glecio-L/AppStreamlit-Laudo_imobiliario.git
cd AppStreamlit-Laudo_imobiliario
```

### 3. Criar e ativar o ambiente virtual

No Windows (PowerShell):
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

No Linux/macOS:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 4. Instalar as dependências
```bash
pip install -r requirements.txt
```

### 5. Configurar as variáveis de ambiente (`.env`)
Copie o arquivo `.env.example` para `.env` e preencha sua chave:

```powershell
Copy-Item .env.example .env
```

Edite o `.env`:
```env
GROQ_API_KEY=gsk_sua_chave_aqui
GROQ_MODEL=qwen/qwen3.8-27b
PROMPT_VERSION=v2
```

### 6. Rodar a aplicação (Streamlit)
```bash
streamlit run app/streamlit_app.py
```
O navegador abrirá automaticamente em `http://localhost:8501`.

---

## 🧪 Avaliação e Testes

### Modo offline (não consome API nem exige chave)
Valida carregamento dos prompts (`v1`, `v2`), preparação de imagens, JSON Schema estrito e casos de referência:
```bash
python avaliacao/avaliar.py
```

### Modo live (usa a API gratuita do Groq)
Com a `GROQ_API_KEY` configurada no `.env`, testa as imagens de `dados/exemplos/` e mede JSON válido, cobertura das 6 categorias do checklist, acerto de `estado_geral` e palavras-chave:
```bash
python avaliacao/avaliar.py --live --prompt v2
```

---

## 🖼️ Prints de Tela

> Adicione aqui capturas de tela da aplicação em funcionamento após configurar sua `GROQ_API_KEY` e rodar `streamlit run app/streamlit_app.py` (ex.: `docs/print_interface.png`, `docs/print_checklist.png`).

- _Tela inicial com upload de fotos e seleção de contexto:_ `(adicione seu print aqui)`
- _Laudo gerado com checklist estruturado e botões de download:_ `(adicione seu print aqui)`

---

## 🌐 Link da Aplicação Publicada

- _(Opcional — se publicar no Streamlit Community Cloud ou Hugging Face Spaces, insira o link aqui.)_
