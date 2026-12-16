"""Script de avaliação do Gerador de Laudos Imobiliários.

Modos de execução:
- Offline (padrão): `python avaliacao/avaliar.py`
  Valida contratos do pipeline (esquema JSON, prompts, preparação de imagens,
  geração de Markdown e casos de teste em `avaliacao/casos_teste.json`).
- Live (com API Groq): `python avaliacao/avaliar.py --live --prompt v2`
  Envia as imagens de `dados/exemplos/` ao Groq e mede taxa de JSON válido,
  cobertura das categorias do checklist, acerto de estado_geral, palavras-chave,
  uso de 'Nao observavel', latência média e consumo de tokens.
"""

import argparse
import json
from pathlib import Path
import sys
import time
import unicodedata

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.config import AVALIACAO_DIR, load_config
from src.groq_client import GeradorLaudoGroq, preparar_imagem_data_url
from src.prompts import listar_versoes_prompt, montar_mensagens_prompt
from src.report import laudo_para_markdown
from src.schemas import LaudoComodo, laudo_json_schema


def _normalizar_texto(texto: str) -> str:
    sem_acento = "".join(
        c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn"
    )
    return sem_acento.lower()


def _avaliar_laudo_contra_esperado(laudo: LaudoComodo, esperado: dict) -> dict:
    categorias_encontradas = {item.categoria for item in laudo.checklist}
    categorias_esperadas = set(esperado.get("categorias_obrigatorias", []))
    cobertura_categorias = (
        len(categorias_encontradas & categorias_esperadas) / len(categorias_esperadas)
        if categorias_esperadas
        else 1.0
    )

    acerto_estado = laudo.estado_geral == esperado.get("estado_geral")

    texto_completo = _normalizar_texto(laudo.model_dump_json())
    palavras = esperado.get("palavras_chave", [])
    palavras_encontradas = [
        p for p in palavras if _normalizar_texto(p) in texto_completo
    ]
    taxa_palavras = len(palavras_encontradas) / len(palavras) if palavras else 1.0

    qtd_nao_obs = sum(1 for item in laudo.checklist if item.status == "Nao observavel")

    return {
        "cobertura_categorias": cobertura_categorias,
        "acerto_estado": acerto_estado,
        "taxa_palavras": taxa_palavras,
        "palavras_encontradas": palavras_encontradas,
        "total_itens_checklist": len(laudo.checklist),
        "qtd_nao_observavel": qtd_nao_obs,
    }


def executar_avaliacao_offline(casos: list[dict]) -> bool:
    print(f"=== Avaliação Offline ({len(casos)} casos de teste) ===")

    versoes = listar_versoes_prompt()
    assert "v1" in versoes and "v2" in versoes, f"Prompts esperados não encontrados: {versoes}"
    print(f"[OK] Prompts carregados: {versoes}")

    schema = laudo_json_schema()
    assert schema.get("strict") is True, "Schema deve ter strict=True"
    print(f"[OK] JSON Schema estrito válido (nome: {schema['name']})")

    tudo_ok = True
    for caso in casos:
        caminhos = [ROOT_DIR / img for img in caso["imagens"]]
        faltantes = [p for p in caminhos if not p.exists()]
        if faltantes:
            print(f"[ERRO] Imagem(ns) ausente(s) em {caso['id']}: {faltantes}")
            tudo_ok = False
            continue

        for img_path in caminhos:
            data_url = preparar_imagem_data_url(img_path.read_bytes())
            assert data_url.startswith("data:image/jpeg;base64,")

        sys_p, usr_p = montar_mensagens_prompt(
            versao="v2",
            tipo_vistoria=caso["tipo_vistoria"],
            nome_comodo_informado=caso["nome_comodo_informado"],
            observacoes_usuario=caso["observacoes_usuario"],
        )
        assert len(sys_p) > 50 and len(usr_p) > 50

        if "laudo_referencia" in caso:
            laudo = LaudoComodo.model_validate(caso["laudo_referencia"])
            md = laudo_para_markdown(laudo, {"tipo_vistoria": caso["tipo_vistoria"]})
            assert "# Laudo de Vistoria" in md
            metricas = _avaliar_laudo_contra_esperado(laudo, caso["esperado"])
            print(
                f"[OK] {caso['id']} ({len(caminhos)} foto(s)): estado={laudo.estado_geral} | "
                f"cobertura_cat={metricas['cobertura_categorias']:.0%} | "
                f"palavras={metricas['taxa_palavras']:.0%}"
            )
        else:
            print(
                f"[OK] {caso['id']} ({len(caminhos)} foto(s)): entrada e prompt validados"
            )

    return tudo_ok


def executar_avaliacao_live(
    casos: list[dict], versao_prompt: str, delay_s: float = 1.5, json_out: str | None = None
) -> bool:
    config = load_config()
    if not config.groq_api_key:
        print("[ERRO] GROQ_API_KEY não configurada no .env para rodar --live.")
        return False

    print(
        f"\n=== Avaliação Live (Groq: {config.groq_model} | prompt: {versao_prompt} | {len(casos)} casos) ==="
    )
    gerador = GeradorLaudoGroq(api_key=config.groq_api_key, model=config.groq_model)

    acertos_estado = 0
    soma_cobertura = 0.0
    soma_palavras = 0.0
    soma_latencia = 0.0
    soma_tokens_in = 0
    soma_tokens_out = 0
    soma_nao_obs = 0
    json_validos = 0
    detalhes: list[dict] = []

    for idx, caso in enumerate(casos):
        imgs_bytes = [(ROOT_DIR / p).read_bytes() for p in caso["imagens"]]
        t0 = time.perf_counter()
        try:
            res = gerador.gerar_laudo(
                imagens_bytes=imgs_bytes,
                versao_prompt=versao_prompt,
                tipo_vistoria=caso["tipo_vistoria"],
                nome_comodo_informado=caso["nome_comodo_informado"],
                observacoes_usuario=caso["observacoes_usuario"],
            )
            dt = time.perf_counter() - t0
            json_validos += 1
            metricas = _avaliar_laudo_contra_esperado(res.laudo, caso["esperado"])
            acertos_estado += int(metricas["acerto_estado"])
            soma_cobertura += metricas["cobertura_categorias"]
            soma_palavras += metricas["taxa_palavras"]
            soma_latencia += dt
            soma_tokens_in += res.tokens_prompt or 0
            soma_tokens_out += res.tokens_resposta or 0
            soma_nao_obs += metricas["qtd_nao_observavel"]

            detalhes.append(
                {
                    "id": caso["id"],
                    "ok": True,
                    "latencia_s": round(dt, 2),
                    "tokens_prompt": res.tokens_prompt,
                    "tokens_resposta": res.tokens_resposta,
                    "tipo_comodo": res.laudo.tipo_comodo,
                    "estado_geral": res.laudo.estado_geral,
                    "esperado_estado": caso["esperado"]["estado_geral"],
                    **metricas,
                }
            )
            print(
                f"[LIVE] {caso['id']} -> '{res.laudo.tipo_comodo}' | "
                f"estado={res.laudo.estado_geral} | "
                f"cat={metricas['cobertura_categorias']:.0%} | "
                f"pal={metricas['taxa_palavras']:.0%} | "
                f"nao_obs={metricas['qtd_nao_observavel']} | "
                f"{dt:.2f}s"
            )
        except Exception as exc:
            dt = time.perf_counter() - t0
            detalhes.append({"id": caso["id"], "ok": False, "erro": str(exc), "latencia_s": round(dt, 2)})
            print(f"[FALHA] {caso['id']} ({dt:.2f}s): {exc}")

        if idx < len(casos) - 1 and delay_s > 0:
            time.sleep(delay_s)

    total = len(casos)
    resumo = {
        "modelo": config.groq_model,
        "versao_prompt": versao_prompt,
        "total_casos": total,
        "json_validos": json_validos,
        "acertos_estado": acertos_estado,
        "cobertura_media_categorias": round(soma_cobertura / total, 4),
        "cobertura_media_palavras": round(soma_palavras / total, 4),
        "latencia_media_s": round(soma_latencia / max(json_validos, 1), 2),
        "tokens_prompt_medio": round(soma_tokens_in / max(json_validos, 1), 1),
        "tokens_resposta_medio": round(soma_tokens_out / max(json_validos, 1), 1),
        "nao_observavel_medio": round(soma_nao_obs / max(json_validos, 1), 2),
        "detalhes": detalhes,
    }

    print("\n--- Resumo Live ---")
    print(f"JSON válido: {json_validos}/{total} ({json_validos / total:.0%})")
    print(f"Acerto estado_geral: {acertos_estado}/{total} ({acertos_estado / total:.0%})")
    print(f"Cobertura média de categorias: {resumo['cobertura_media_categorias']:.0%}")
    print(f"Cobertura média de palavras-chave: {resumo['cobertura_media_palavras']:.0%}")
    print(f"Latência média: {resumo['latencia_media_s']:.2f}s")
    print(
        f"Tokens médios/chamada: entrada={resumo['tokens_prompt_medio']:.0f} | "
        f"saída={resumo['tokens_resposta_medio']:.0f}"
    )
    print(f"Itens 'Nao observavel' médios/laudo: {resumo['nao_observavel_medio']:.2f}")

    if json_out:
        Path(json_out).write_text(
            json.dumps(resumo, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    return json_validos == total


def main() -> int:
    parser = argparse.ArgumentParser(description="Avaliação do Gerador de Laudos")
    parser.add_argument(
        "--live",
        action="store_true",
        help="Executa os casos de teste contra a API real do Groq (requer GROQ_API_KEY).",
    )
    parser.add_argument(
        "--prompt",
        default="v2",
        help="Versão do prompt para o modo --live (padrão: v2).",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=1.5,
        help="Intervalo em segundos entre chamadas no modo --live.",
    )
    parser.add_argument(
        "--json-out",
        default="",
        help="Caminho opcional para salvar o resumo detalhado em JSON.",
    )
    args = parser.parse_args()

    casos_path = AVALIACAO_DIR / "casos_teste.json"
    casos = json.loads(casos_path.read_text(encoding="utf-8"))

    ok = executar_avaliacao_offline(casos)
    if args.live:
        ok = (
            executar_avaliacao_live(
                casos,
                args.prompt,
                delay_s=args.delay,
                json_out=args.json_out or None,
            )
            and ok
        )

    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
