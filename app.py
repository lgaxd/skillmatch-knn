import traceback
import joblib
import numpy as np
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

try:
    model_knn = joblib.load('model_knn.joblib')
    scaler = joblib.load('scaler.joblib')
    nomes_carreiras = joblib.load('nomes_carreiras.joblib')
    nomes_skills = joblib.load('nomes_skills.joblib')
    model_regressao = joblib.load('model_regressao.joblib')
    
    print("--- Modelos e artefatos carregados com sucesso ---")
    print(f"Modelo KNN (Recomendação) carregado.")
    print(f"Modelo Regressão (Salário) carregado.")
    print(f"Skills esperadas (na ordem): {nomes_skills}")

except FileNotFoundError:
    print("ERRO: Arquivos .joblib não encontrados.")
    print("Certifique-se de executar o notebook .ipynb completo primeiro.")
    exit() 
except Exception as e:
    print(f"Erro ao carregar modelos: {e}")
    exit()

def processar_input_skills(skills_usuario):
    perfil_usuario_lista = []
    for skill in nomes_skills:
        valor_skill = skills_usuario.get(skill)
        if valor_skill is None:
            raise ValueError(f'Skill obrigatória ausente no JSON: {skill}')
        perfil_usuario_lista.append(valor_skill)
    return [perfil_usuario_lista]

@app.route('/recomendar', methods=['POST'])
def recomendar():
    try:
        dados_usuario = request.get_json()
        if not dados_usuario or 'skills' not in dados_usuario:
            return jsonify({'erro': 'JSON inválido. Esperado: {"skills": {...}}'}), 400

        perfil_usuario_raw = processar_input_skills(dados_usuario['skills'])
        perfil_usuario_scaled = scaler.transform(perfil_usuario_raw)
        distances, indices = model_knn.kneighbors(perfil_usuario_scaled)
        
        indices_vizinhos = indices[0]
        distancias_vizinhos = distances[0]

        recomendacoes = []
        for i, index in enumerate(indices_vizinhos):
            recomendacoes.append({
                'rank': i + 1,
                'carreira': nomes_carreiras[index],
                'distancia': round(float(distancias_vizinhos[i]), 4)
            })

        return jsonify({
            'perfil_enviado': dados_usuario['skills'],
            'recomendacoes': recomendacoes
        })

    except ValueError as ve:
        return jsonify({'erro': str(ve)}), 400
    except Exception as e:
        traceback.print_exc() 
        return jsonify({'erro': f'Ocorreu um erro interno no servidor: {str(e)}'}), 500

@app.route('/prever_salario', methods=['POST'])
def prever_salario():
    try:
        dados_usuario = request.get_json()
        if not dados_usuario or 'skills' not in dados_usuario:
            return jsonify({'erro': 'JSON inválido. Esperado: {"skills": {...}}'}), 400

        perfil_usuario_raw = processar_input_skills(dados_usuario['skills'])
        salario_previsto = model_regressao.predict(perfil_usuario_raw)
        
        salario_formatado = f"R$ {salario_previsto[0]:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

        return jsonify({
            'perfil_enviado': dados_usuario['skills'],
            'salario_medio_previsto': salario_formatado
        })

    except ValueError as ve:
        return jsonify({'erro': str(ve)}), 400
    except Exception as e:
        traceback.print_exc() 
        return jsonify({'erro': f'Ocorreu um erro interno no servidor: {str(e)}'}), 500

@app.route('/', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'API do SkillMatch (com 2 Modelos) está no ar!',
        'modelo_1': 'Recomendação de Carreiras (KNN)',
        'modelo_2': 'Previsão de Salário (Regressão)',
    })

if __name__ == '__main__':
    print("--- Iniciando servidor Flask (API com 2 Modelos) ---")
    print(f"Servidor rodando em http://127.0.0.1:5000/")
    print(f"Use o script 'test_api.py' para testar os endpoints POST.")
    app.run(host='0.0.0.0', port=5000, debug=True)