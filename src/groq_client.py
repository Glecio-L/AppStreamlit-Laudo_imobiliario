"""Cliente multimodal para a API gratuita do Groq e utilitários de imagem."""

import base64
from dataclasses import dataclass
import io
import json
from pathlib import Path
from typing import Sequence

from groq import BadRequestError, Groq
from PIL import Image, ImageOps

from src.config import DEFAULT_MODEL, MAX_IMAGES_PER_REQUEST
from src.prompts import montar_mensagens_prompt
from src.schemas import LaudoComodo, laudo_json_schema


@dataclass(frozen=True)
class ResultadoGeracao:
    """Resultado completo de uma geração de laudo."""

    laudo: LaudoComodo
    modelo_usado: str
    versao_prompt: str
    tokens_prompt: int | None
    tokens_resposta: int | None
    raw_json: str


def preparar_imagem_data_url(image_bytes: bytes, max_side: int = 1280) -> str:
    """Normaliza orientação/formato, redimensiona e converte imagem para data URL JPEG."""
    with Image.open(io.BytesIO(image_bytes)) as img:
        img = ImageOps.exif_transpose(img)
        if img.mode != "RGB":
            img = img.convert("RGB")
        if max(img.size) > max_side:
            img.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)
        buffer = io.BytesIO()
        img.save(buffer, format="JPEG", quality=85, optimize=True)
    encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
    return f"data:image/jpeg;base64,{encoded}"


def carregar_imagens_de_caminhos(caminhos: Sequence[str | Path]) -> list[bytes]:
    """Lê arquivos de imagem do disco e retorna lista de bytes."""
    return [Path(c).read_bytes() for c in caminhos]


class GeradorLaudoGroq:
    """Orquestra chamadas multimodais ao Groq para gerar laudos estruturados."""

    def __init__(self, api_key: str, model: str = DEFAULT_MODEL) -> None:
        if not api_key or not api_key.strip():
            raise ValueError(
                "GROQ_API_KEY não configurada. Adicione sua chave no arquivo .env antes de gerar o laudo."
            )
        self.model = model
        self.client = Groq(api_key=api_key.strip())

    def gerar_laudo(
        self,
        imagens_bytes: Sequence[bytes],
        versao_prompt: str = "v2",
        tipo_vistoria: str = "Entrada",
        nome_comodo_informado: str | None = None,
        observacoes_usuario: str | None = None,
    ) -> ResultadoGeracao:
        """Envia até 5 imagens do cômodo para o Groq e retorna um LaudoComodo validado."""
        if not imagens_bytes:
            raise ValueError("Envie pelo menos uma foto do cômodo para gerar o laudo.")
        if len(imagens_bytes) > MAX_IMAGES_PER_REQUEST:
            raise ValueError(
                f"Limite de {MAX_IMAGES_PER_REQUEST} fotos por análise na API Groq."
            )

        system_prompt, user_prompt = montar_mensagens_prompt(
            versao=versao_prompt,
            tipo_vistoria=tipo_vistoria,
            nome_comodo_informado=nome_comodo_informado,
            observacoes_usuario=observacoes_usuario,
        )

        content_parts: list[dict] = [{"type": "text", "text": user_prompt}]
        for img_bytes in imagens_bytes:
            data_url = preparar_imagem_data_url(img_bytes)
            content_parts.append(
                {"type": "image_url", "image_url": {"url": data_url}}
            )

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": content_parts},
        ]

        schema = laudo_json_schema()
        try:
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                response_format={"type": "json_schema", "json_schema": schema},
                temperature=0.1,
                max_completion_tokens=2048,
            )
        except BadRequestError:
            # Fallback caso o modelo escolhido não aceite json_schema estrito.
            schema_txt = json.dumps(schema["schema"], ensure_ascii=False)
            messages[0]["content"] = (
                f"{system_prompt}\n\nResponda APENAS com um objeto JSON válido seguindo este schema:\n{schema_txt}"
            )
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                response_format={"type": "json_object"},
                temperature=0.1,
                max_completion_tokens=2048,
            )

        raw_content = completion.choices[0].message.content or ""
        laudo = LaudoComodo.model_validate_json(raw_content)

        usage = getattr(completion, "usage", None)
        return ResultadoGeracao(
            laudo=laudo,
            modelo_usado=self.model,
            versao_prompt=versao_prompt,
            tokens_prompt=getattr(usage, "prompt_tokens", None),
            tokens_resposta=getattr(usage, "completion_tokens", None),
            raw_json=raw_content,
        )
