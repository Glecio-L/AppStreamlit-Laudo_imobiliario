"""Carregamento e montagem dos prompts versionados da pasta prompts/."""

import re

from src.config import PROMPTS_DIR
from src.contexto import montar_contexto_vistoria


def listar_versoes_prompt() -> list[str]:
    """Retorna as versões disponíveis em prompts/ (ex.: ['v1', 'v2'])."""
    if not PROMPTS_DIR.exists():
        return []
    versoes = [
        arquivo.stem
        for arquivo in PROMPTS_DIR.glob("v*.txt")
        if re.fullmatch(r"v\d+", arquivo.stem)
    ]
    return sorted(versoes, key=lambda v: int(v[1:]))


def carregar_prompt(versao: str = "v2") -> str:
    """Lê o arquivo de prompt correspondente à versão informada."""
    caminho = PROMPTS_DIR / f"{versao}.txt"
    if not caminho.exists():
        disponiveis = listar_versoes_prompt()
        raise FileNotFoundError(
            f"Prompt '{versao}' não encontrado em {PROMPTS_DIR}. Disponíveis: {disponiveis}"
        )
    return caminho.read_text(encoding="utf-8").strip()


def montar_mensagens_prompt(
    versao: str = "v2",
    tipo_vistoria: str = "Entrada",
    nome_comodo_informado: str | None = None,
    observacoes_usuario: str | None = None,
) -> tuple[str, str]:
    """Retorna (system_prompt, user_prompt) prontos para enviar ao modelo multimodal."""
    system_prompt = carregar_prompt(versao)
    contexto = montar_contexto_vistoria(
        tipo_vistoria=tipo_vistoria,
        nome_comodo_informado=nome_comodo_informado,
        observacoes_usuario=observacoes_usuario,
    )
    user_prompt = (
        "Analise as imagens enviadas do cômodo e gere um laudo de vistoria em JSON "
        "seguindo rigorosamente o esquema estruturado.\n\n"
        f"{contexto}"
    )
    return system_prompt, user_prompt
