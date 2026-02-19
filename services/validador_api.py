from datetime import date
from decimal import Decimal
from dateutil import parser


def comparar_valor(valor_informado: float, valor_banco: str, tolerancia=Decimal("0.01")) -> bool:
    v_inf = Decimal(str(valor_informado))
    v_banco = Decimal(valor_banco)
    return abs(v_inf - v_banco) <= tolerancia


def extrair_data_banco(horario_iso: str) -> date:
    return parser.isoparse(horario_iso).date()


def validar_comprovante_pix(
    end_to_end: str,
    valor_informado: float,
    data_informada: date,
    consultar_api_fn
) -> dict:

    resultado_api = consultar_api_fn(end_to_end)

    # API não encontrou ou erro → segue fluxo normal
    if resultado_api.get("status") != "OK":
        return {
            "acao": "CRIAR_REGISTRO",
            "status_final": resultado_api.get("status"),
            "mensagem_usuario": None,
            "resultado_api": resultado_api
        }

    valor_ok = comparar_valor(valor_informado, resultado_api["valor"])
    data_banco = extrair_data_banco(resultado_api["horario"])
    data_ok = data_informada == data_banco

    if valor_ok and data_ok:
        return {
            "acao": "CRIAR_REGISTRO",
            "status_final": "VALIDADO_AUTOMATICO",
            "mensagem_usuario": None,
            "resultado_api": resultado_api
        }

    mensagem = (
        "⚠️ O comprovante foi encontrado no banco, mas os dados informados não conferem.\n\n"
        f"• Valor informado: R$ {valor_informado:.2f}\n"
        f"• Valor no banco: R$ {resultado_api['valor']}\n\n"
        f"• Data informada: {data_informada.strftime('%d/%m/%Y')}\n"
        f"• Data no banco: {data_banco.strftime('%d/%m/%Y')}\n\n"
        "Verifique os dados e tente novamente."
    )

    return {
        "acao": "BLOQUEAR",
        "status_final": "INCONSISTENTE",
        "mensagem_usuario": mensagem,
        "resultado_api": resultado_api
    }