"""Formatadores do laudo estruturado para Markdown e JSON."""

from datetime import datetime
from typing import Any

from src.schemas import LaudoComodo


def laudo_para_json(laudo: LaudoComodo) -> str:
    """Serializa o laudo validado em JSON formatado UTF-8."""
    return laudo.model_dump_json(indent=2)


def laudo_para_markdown(
    laudo: LaudoComodo, metadata: dict[str, Any] | None = None
) -> str:
    """Converte um LaudoComodo em relatório Markdown pronto para download."""
    agora = datetime.now().strftime("%d/%m/%Y %H:%M")
    linhas = [
        f"# Laudo de Vistoria — {laudo.tipo_comodo}",
        "",
        f"- **Data de emissão:** {agora}",
        f"- **Estado geral:** {laudo.estado_geral}",
    ]

    if metadata:
        if metadata.get("tipo_vistoria"):
            linhas.append(f"- **Tipo de vistoria:** {metadata['tipo_vistoria']}")
        if metadata.get("modelo_usado"):
            linhas.append(f"- **Modelo:** `{metadata['modelo_usado']}`")
        if metadata.get("versao_prompt"):
            linhas.append(f"- **Versão do prompt:** `{metadata['versao_prompt']}`")

    linhas.extend(
        [
            "",
            "## Resumo Executivo",
            laudo.resumo_executivo,
            "",
            "## Checklist Estruturado",
            "| Categoria | Item | Status | Evidência Visual | Observação |",
            "|---|---|---|---|---|",
        ]
    )

    for item in laudo.checklist:
        evid = item.evidencia_visual.replace("|", "/")
        obs = item.observacao.replace("|", "/")
        linhas.append(
            f"| {item.categoria} | {item.item} | **{item.status}** | {evid} | {obs} |"
        )

    def _secao_lista(titulo: str, valores: list[str], vazio: str) -> None:
        linhas.extend(["", f"## {titulo}"])
        if not valores:
            linhas.append(f"- {vazio}")
        else:
            for val in valores:
                linhas.append(f"- {val}")

    _secao_lista("Pontos de Atenção", laudo.pontos_atencao, "Nenhum ponto crítico identificado.")
    _secao_lista(
        "Itens Não Observáveis nas Fotos",
        laudo.itens_nao_observaveis,
        "Todos os itens principais foram visíveis nas imagens.",
    )
    _secao_lista("Recomendações", laudo.recomendacoes, "Nenhuma ação corretiva imediata.")

    linhas.append("")
    return "\n".join(linhas)
