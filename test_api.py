import requests
import json

URL_RECOMENDAR = "http://127.0.0.1:5000/recomendar"
URL_PREVER_SALARIO = "http://127.0.0.1:5000/prever_salario"

DADOS_TESTE = {
    "skills": {
        "Engenharia_Software": 10,
        "Analise_Dados": 10,
        "Gestao_Projetos": 4,
        "Design_UX": 2,
        "Comunicacao": 7,
        "Marketing_Digital": 1,
        "Pensamento_Critico": 9,
        "Lideranca": 7,
        "Negociacao": 5,
        "Financas": 8,
        "Criatividade": 5
    }
}

def testar_recomendacao():
    print(f"- 1. Testando: {URL_RECOMENDAR}")
    try:
        response = requests.post(URL_RECOMENDAR, json=DADOS_TESTE)
        if response.status_code == 200:
            print("Resposta (Recomendação):")
            print(json.dumps(response.json(), indent=2))
        else:
            print(f"Erro {response.status_code}: {response.text}")
    except Exception as e:
        print(f"ERRO DE CONEXÃO: {e}")

def testar_salario():
    print(f"\n- 2. Testando: {URL_PREVER_SALARIO}")
    try:
        response = requests.post(URL_PREVER_SALARIO, json=DADOS_TESTE)
        if response.status_code == 200:
            print("Resposta (Salário):")
            print(json.dumps(response.json(), indent=2))
        else:
            print(f"Erro {response.status_code}: {response.text}")
    except Exception as e:
        print(f"ERRO DE CONEXÃO: {e}")

if __name__ == "__main__":
    testar_recomendacao()
    testar_salario()