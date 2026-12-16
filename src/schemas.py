"""Esquemas Pydantic e JSON Schema estrito para o laudo estruturado de vistoria."""

from typing import Any, Literal

from pydantic import BaseModel, Field

StatusConservacao = Literal["Bom", "Regular", "Ruim", "Nao observavel"]
EstadoGeral = Literal["Bom", "Regular", "Ruim"]
CategoriaChecklist = Literal[
    "Piso",
    "Paredes e Teto",
    "Esquadrias",
    "Eletrica e Iluminacao",
    "Hidraulica e Loucas",
    "Conservacao e Limpeza",
]


class ItemChecklist(BaseModel):
    """Item individual do checklist de vistoria do cômodo."""

    categoria: CategoriaChecklist = Field(
        description="Categoria padrão da vistoria imobiliária."
    )
    item: str = Field(
        min_length=2,
        description="Nome curto do elemento inspecionado (ex.: Pintura, Piso cerâmico, Janela).",
    )
    status: StatusConservacao = Field(
        description="Classificação visual: Bom, Regular, Ruim ou Nao observavel."
    )
    evidencia_visual: str = Field(
        min_length=2,
        description="Descrição objetiva do que está visível na imagem que justifica o status.",
    )
    observacao: str = Field(
        min_length=2,
        description="Detalhes adicionais ou recomendação prática (ou 'Sem ressalvas').",
    )


class LaudoComodo(BaseModel):
    """Laudo estruturado completo gerado a partir das fotos de um cômodo."""

    tipo_comodo: str = Field(
        min_length=2,
        description="Cômodo identificado (ex.: Sala, Quarto, Cozinha, Banheiro).",
    )
    estado_geral: EstadoGeral = Field(
        description="Classificação geral de conservação do cômodo: Bom, Regular ou Ruim."
    )
    resumo_executivo: str = Field(
        min_length=10,
        description="Síntese objetiva das condições gerais encontradas nas fotos.",
    )
    checklist: list[ItemChecklist] = Field(
        min_length=1,
        description="Lista estruturada de itens avaliados no cômodo.",
    )
    pontos_atencao: list[str] = Field(
        default_factory=list,
        description="Lista de avarias, desgastes ou irregularidades identificadas.",
    )
    itens_nao_observaveis: list[str] = Field(
        default_factory=list,
        description="Elementos relevantes que não aparecem ou não podem ser confirmados pelas fotos.",
    )
    recomendacoes: list[str] = Field(
        default_factory=list,
        description="Sugestões de manutenção, reparo ou conferência presencial.",
    )


def laudo_json_schema() -> dict[str, Any]:
    """Retorna o JSON Schema achatado compatível com strict=True da API do Groq."""
    item_properties = {
        "categoria": {
            "type": "string",
            "enum": [
                "Piso",
                "Paredes e Teto",
                "Esquadrias",
                "Eletrica e Iluminacao",
                "Hidraulica e Loucas",
                "Conservacao e Limpeza",
            ],
        },
        "item": {"type": "string"},
        "status": {
            "type": "string",
            "enum": ["Bom", "Regular", "Ruim", "Nao observavel"],
        },
        "evidencia_visual": {"type": "string"},
        "observacao": {"type": "string"},
    }

    return {
        "name": "laudo_vistoria_comodo",
        "strict": True,
        "schema": {
            "type": "object",
            "properties": {
                "tipo_comodo": {"type": "string"},
                "estado_geral": {
                    "type": "string",
                    "enum": ["Bom", "Regular", "Ruim"],
                },
                "resumo_executivo": {"type": "string"},
                "checklist": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": item_properties,
                        "required": list(item_properties.keys()),
                        "additionalProperties": False,
                    },
                },
                "pontos_atencao": {
                    "type": "array",
                    "items": {"type": "string"},
                },
                "itens_nao_observaveis": {
                    "type": "array",
                    "items": {"type": "string"},
                },
                "recomendacoes": {
                    "type": "array",
                    "items": {"type": "string"},
                },
            },
            "required": [
                "tipo_comodo",
                "estado_geral",
                "resumo_executivo",
                "checklist",
                "pontos_atencao",
                "itens_nao_observaveis",
                "recomendacoes",
            ],
            "additionalProperties": False,
        },
    }
