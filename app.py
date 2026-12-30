
from flask import Flask, render_template, request, redirect, url_for
import json
import os

app = Flask(__name__)

# Caminho do arquivo que armazena as tarefas
ARQUIVO = os.path.join(os.path.dirname(__file__), "tarefas.json")


# Função para carregar as tarefas
def carregar_tarefas():
    if not os.path.exists(ARQUIVO):
        return []

    try:
        with open(ARQUIVO, "r", encoding="utf-8") as arquivo:
            conteudo = arquivo.read().strip()

            if not conteudo:
                return []

            tarefas = json.loads(conteudo)

            if isinstance(tarefas, list):
                return tarefas

            return []

    except json.JSONDecodeError:
        return []



# Função para salvar as tarefas
def salvar_tarefas(tarefas):
    with open(ARQUIVO, "w", encoding="utf-8") as arquivo:
        json.dump(tarefas, arquivo, ensure_ascii=False, indent=4)


# Página inicial
@app.route("/")
def inicio():
    tarefas = carregar_tarefas()

    # Filtro por prioridade
    prioridade = request.args.get("prioridade")

    if prioridade in ["Baixa", "Média", "Alta"]:
        tarefas = [
            tarefa for tarefa in tarefas
            if tarefa["prioridade"] == prioridade
        ]

    return render_template("index.html", tarefas=tarefas)


# Cadastrar uma tarefa
@app.route("/adicionar", methods=["POST"])
def adicionar():
    titulo = request.form.get("titulo", "").strip()
    prioridade = request.form.get("prioridade", "Média")

    if not titulo:
        return redirect(url_for("inicio"))

    if prioridade not in ["Baixa", "Média", "Alta"]:
        prioridade = "Média"

    tarefas = carregar_tarefas()

    nova_tarefa = {
        "id": max([t["id"] for t in tarefas], default=0) + 1,
        "titulo": titulo,
        "prioridade": prioridade,
        "status": "Pendente"
    }

    tarefas.append(nova_tarefa)
    salvar_tarefas(tarefas)

    return redirect(url_for("inicio"))


# Editar uma tarefa
@app.route("/editar/<int:id>", methods=["POST"])
def editar(id):
    tarefas = carregar_tarefas()

    titulo = request.form.get("titulo", "").strip()
    prioridade = request.form.get("prioridade")
    status = request.form.get("status")

    for tarefa in tarefas:
        if tarefa["id"] == id:
            if titulo:
                tarefa["titulo"] = titulo

            if prioridade in ["Baixa", "Média", "Alta"]:
                tarefa["prioridade"] = prioridade

            if status in ["Pendente", "Em andamento", "Concluída"]:
                tarefa["status"] = status

            break

    salvar_tarefas(tarefas)

    return redirect(url_for("inicio"))


# Excluir uma tarefa
@app.route("/excluir/<int:id>", methods=["POST"])
def excluir(id):
    tarefas = carregar_tarefas()

    tarefas = [
        tarefa for tarefa in tarefas
        if tarefa["id"] != id
    ]

    salvar_tarefas(tarefas)

    return redirect(url_for("inicio"))


# Executar o sistema
if __name__ == "__main__":
    app.run(debug=True)
