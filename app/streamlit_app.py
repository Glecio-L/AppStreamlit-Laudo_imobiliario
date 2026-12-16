"""Interface Streamlit do Gerador de Laudos Imobiliários Multimodal.

Este arquivo apenas orquestra a interface de usuário sobre os módulos de src/.
"""

from pathlib import Path
import sys

import streamlit as st

# Garante importação de src/ ao rodar `streamlit run app/streamlit_app.py`
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.config import AVAILABLE_MODELS, EXEMPLOS_DIR, MAX_IMAGES_PER_REQUEST, load_config
from src.groq_client import GeradorLaudoGroq
from src.prompts import listar_versoes_prompt
from src.report import laudo_para_json, laudo_para_markdown

STATUS_BADGE = {
    "Bom": "🟢 Bom",
    "Regular": "🟡 Regular",
    "Ruim": "🔴 Ruim",
    "Nao observavel": "⚪ Não observável",
}


def _listar_exemplos() -> list[Path]:
    if not EXEMPLOS_DIR.exists():
        return []
    exts = {".jpg", ".jpeg", ".png", ".webp"}
    return sorted(p for p in EXEMPLOS_DIR.iterdir() if p.suffix.lower() in exts)


def main() -> None:
    st.set_page_config(
        page_title="Gerador de Laudo Imobiliário Multimodal",
        page_icon="🏠",
        layout="wide",
    )

    config = load_config()
    versoes_prompt = listar_versoes_prompt() or ["v2"]

    st.title("🏠 Gerador de Laudo de Vistoria a partir de Fotos")
    st.caption(
        "Projeto acadêmico multimodal — análise visual de cômodos com checklist estruturado via Groq."
    )

    with st.sidebar:
        st.header("Configurações")
        if config.groq_api_key:
            st.success("GROQ_API_KEY carregada do .env")
        else:
            st.warning("GROQ_API_KEY não encontrada no .env")

        api_key_input = st.text_input(
            "Groq API Key (opcional se já estiver no .env)",
            value="",
            type="password",
            placeholder="gsk_...",
        )
        api_key_efetiva = api_key_input.strip() or config.groq_api_key

        modelo = st.selectbox(
            "Modelo multimodal (Groq)",
            options=AVAILABLE_MODELS,
            index=(
                AVAILABLE_MODELS.index(config.groq_model)
                if config.groq_model in AVAILABLE_MODELS
                else 0
            ),
        )
        versao_prompt = st.selectbox(
            "Versão do prompt",
            options=versoes_prompt,
            index=(
                versoes_prompt.index(config.prompt_version)
                if config.prompt_version in versoes_prompt
                else len(versoes_prompt) - 1
            ),
        )
        tipo_vistoria = st.selectbox(
            "Tipo de vistoria",
            options=["Entrada", "Saida", "Preventiva"],
        )

        st.divider()
        st.markdown(
            f"**Limite por análise:** até {MAX_IMAGES_PER_REQUEST} fotos do mesmo cômodo."
        )

    col_esq, col_dir = st.columns([1, 1.3], gap="large")

    with col_esq:
        st.subheader("1. Fotos e Contexto do Cômodo")
        arquivos_upload = st.file_uploader(
            f"Envie de 1 a {MAX_IMAGES_PER_REQUEST} fotos do cômodo",
            type=["jpg", "jpeg", "png", "webp"],
            accept_multiple_files=True,
        )

        exemplos = _listar_exemplos()
        exemplo_selecionado = None
        if exemplos:
            nomes_exemplos = ["(Nenhum — usar upload acima)"] + [p.name for p in exemplos]
            escolha = st.selectbox("Ou teste com um exemplo pronto:", nomes_exemplos)
            if escolha != nomes_exemplos[0]:
                exemplo_selecionado = EXEMPLOS_DIR / escolha

        nome_comodo = st.text_input(
            "Nome/tipo do cômodo (opcional)",
            placeholder="Ex.: Sala de estar, Banheiro social, Cozinha...",
        )
        observacoes = st.text_area(
            "Observações do vistoriador (opcional)",
            placeholder="Ex.: Imóvel desocupado, foco na parede próxima à janela.",
            height=90,
        )

        imagens_bytes: list[bytes] = []
        nomes_imagens: list[str] = []
        if arquivos_upload:
            for arq in arquivos_upload[:MAX_IMAGES_PER_REQUEST]:
                imagens_bytes.append(arq.getvalue())
                nomes_imagens.append(arq.name)
            if len(arquivos_upload) > MAX_IMAGES_PER_REQUEST:
                st.info(
                    f"Foram consideradas apenas as {MAX_IMAGES_PER_REQUEST} primeiras fotos."
                )
        elif exemplo_selecionado is not None:
            imagens_bytes.append(exemplo_selecionado.read_bytes())
            nomes_imagens.append(exemplo_selecionado.name)

        if imagens_bytes:
            st.image(imagens_bytes, caption=nomes_imagens, width=220)

        gerar = st.button(
            "Gerar Laudo Estruturado",
            type="primary",
            use_container_width=True,
            disabled=not imagens_bytes,
        )

    with col_dir:
        st.subheader("2. Laudo e Checklist Estruturado")

        if gerar:
            try:
                with st.spinner("Analisando fotos com o modelo multimodal da Groq..."):
                    gerador = GeradorLaudoGroq(api_key=api_key_efetiva, model=modelo)
                    resultado = gerador.gerar_laudo(
                        imagens_bytes=imagens_bytes,
                        versao_prompt=versao_prompt,
                        tipo_vistoria=tipo_vistoria,
                        nome_comodo_informado=nome_comodo,
                        observacoes_usuario=observacoes,
                    )
                st.session_state["ultimo_resultado"] = resultado
                st.session_state["ultimo_tipo_vistoria"] = tipo_vistoria
            except Exception as exc:
                st.error(f"Erro ao gerar laudo: {exc}")

        resultado = st.session_state.get("ultimo_resultado")
        if resultado is None:
            st.info(
                "Envie ou selecione uma foto à esquerda e clique em **Gerar Laudo Estruturado**."
            )
            return

        laudo = resultado.laudo
        m1, m2, m3 = st.columns(3)
        m1.metric("Cômodo", laudo.tipo_comodo)
        m2.metric("Estado Geral", STATUS_BADGE.get(laudo.estado_geral, laudo.estado_geral))
        m3.metric("Itens no Checklist", len(laudo.checklist))

        st.markdown("**Resumo Executivo**")
        st.write(laudo.resumo_executivo)

        st.markdown("**Checklist de Vistoria**")
        linhas_tabela = [
            {
                "Categoria": item.categoria,
                "Item": item.item,
                "Status": STATUS_BADGE.get(item.status, item.status),
                "Evidência Visual": item.evidencia_visual,
                "Observação": item.observacao,
            }
            for item in laudo.checklist
        ]
        st.dataframe(linhas_tabela, use_container_width=True, hide_index=True)

        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Pontos de Atenção**")
            if laudo.pontos_atencao:
                for p in laudo.pontos_atencao:
                    st.markdown(f"- {p}")
            else:
                st.write("Nenhum ponto crítico identificado.")

            st.markdown("**Recomendações**")
            if laudo.recomendacoes:
                for r in laudo.recomendacoes:
                    st.markdown(f"- {r}")
            else:
                st.write("Nenhuma recomendação imediata.")

        with c2:
            st.markdown("**Itens Não Observáveis**")
            if laudo.itens_nao_observaveis:
                for n in laudo.itens_nao_observaveis:
                    st.markdown(f"- {n}")
            else:
                st.write("Todos os itens principais foram visíveis.")

        st.divider()
        md_str = laudo_para_markdown(
            laudo,
            metadata={
                "tipo_vistoria": st.session_state.get("ultimo_tipo_vistoria", tipo_vistoria),
                "modelo_usado": resultado.modelo_usado,
                "versao_prompt": resultado.versao_prompt,
            },
        )
        json_str = laudo_para_json(laudo)

        d1, d2 = st.columns(2)
        d1.download_button(
            "⬇️ Baixar Laudo (.md)",
            data=md_str.encode("utf-8"),
            file_name="laudo_vistoria.md",
            mime="text/markdown",
            use_container_width=True,
        )
        d2.download_button(
            "⬇️ Baixar JSON Estruturado (.json)",
            data=json_str.encode("utf-8"),
            file_name="laudo_vistoria.json",
            mime="application/json",
            use_container_width=True,
        )

        with st.expander("Ver JSON bruto retornado"):
            st.code(json_str, language="json")


if __name__ == "__main__":
    main()
