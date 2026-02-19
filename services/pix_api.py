import requests
import os

BASE_URL = "https://apipix-backend-prd.azurewebsites.net/api"
PIX_API_KEY="f4cOVAnCMeIsvOSLqOxaC"

def consultar_pagamento_pix(end_to_end_id: str) -> dict:
    api_key = PIX_API_KEY

    if not api_key:
        return {
            "status": "ERRO",
            "mensagem": "API Key não configurada"
        }

    try:
        response = requests.get(
            f"{BASE_URL}/itau/cob/pagamentos/{end_to_end_id}",
            headers={
                "Accept": "application/json",
                "Api-Key": api_key
            },
            timeout=10
        )

        if response.status_code == 200:
            return {
                "status": "OK",
                "mensagem": "Pagamento encontrado"
            }

        if response.status_code == 404:
            return {
                "status": "NAO_ENCONTRADO",
                "mensagem": "Pagamento não encontrado no banco"
            }

        return {
            "status": "ERRO",
            "mensagem": f"Erro da API ({response.status_code})"
        }

    except requests.exceptions.Timeout:
        return {
            "status": "ERRO",
            "mensagem": "Timeout ao consultar API PIX"
        }

    except Exception as e:
        return {
            "status": "ERRO",
            "mensagem": str(e)
        }