"""Contexto técnico de vistoria imobiliária injetado nas chamadas ao modelo."""

CRITERIOS_CONSERVACAO: dict[str, str] = {
    "Bom": "Sem danos aparentes, manchas, trincas, desgaste acentuado ou necessidade de reparo.",
    "Regular": "Sinais leves de uso (pequenos riscos, sujeira superficial, desgaste leve) sem comprometer o funcionamento.",
    "Ruim": "Avarias evidentes (infiltração, mofo, rachaduras, peças quebradas, falta de acabamento ou risco elétrico).",
    "Nao observavel": "Item não aparece nas fotos ou o ângulo/iluminação não permite avaliação confiável.",
}

CATEGORIAS_CHECKLIST: list[str] = [
    "Piso",
    "Paredes e Teto",
    "Esquadrias",
    "Eletrica e Iluminacao",
    "Hidraulica e Loucas",
    "Conservacao e Limpeza",
]

ORIENTACOES_TIPO_VISTORIA: dict[str, str] = {
    "Entrada": "Registrar o estado inicial do imóvel antes da ocupação, detalhando avarias preexistentes.",
    "Saida": "Comparar condições visuais atuais visando identificar desgastes além do uso natural.",
    "Preventiva": "Inspeção periódica para detectar pontos de umidade, fissuras, falhas elétricas ou manutenção necessária.",
}


def montar_contexto_vistoria(
    tipo_vistoria: str = "Entrada",
    nome_comodo_informado: str | None = None,
    observacoes_usuario: str | None = None,
) -> str:
    """Monta um bloco de contexto técnico padronizado para orientar o VLM."""
    orientacao = ORIENTACOES_TIPO_VISTORIA.get(
        tipo_vistoria, ORIENTACOES_TIPO_VISTORIA["Entrada"]
    )
    criterios_fmt = "\n".join(
        f"- {chave}: {desc}" for chave, desc in CRITERIOS_CONSERVACAO.items()
    )
    categorias_fmt = ", ".join(CATEGORIAS_CHECKLIST)

    linhas = [
        f"Tipo de vistoria: {tipo_vistoria} — {orientacao}",
        f"Categorias obrigatórias a considerar no checklist: {categorias_fmt}.",
        "Critérios de classificação:\n" + criterios_fmt,
    ]

    if nome_comodo_informado and nome_comodo_informado.strip():
        linhas.append(f"Cômodo informado pelo usuário: {nome_comodo_informado.strip()}")

    if observacoes_usuario and observacoes_usuario.strip():
        linhas.append(f"Observações adicionais do vistoriador: {observacoes_usuario.strip()}")

    return "\n\n".join(linhas)
