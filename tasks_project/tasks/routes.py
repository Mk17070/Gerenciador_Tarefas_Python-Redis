from flask import Blueprint, render_template, request, redirect, url_for, jsonify
import redis
import json
from datetime import datetime

# Configuração da conexão com o Redis
redis_client = redis.StrictRedis(host='localhost', port=6379, decode_responses=True)

#Padrão Usado para a criação da chave valor no Redis
REDIS_TASKS_KEY = "tasks"

# Cria o Blueprint para as tarefas
tasks_blueprint = Blueprint('tasks', __name__)


#Função para a listagem das tarefas no template list_tasks.html
@tasks_blueprint.route('/')
def list_tasks():
    tasks = redis_client.lrange(REDIS_TASKS_KEY, 0, -1)
    tasks = [json.loads(task) for task in tasks]  
    return render_template('list_tasks.html', tasks=tasks)


#Função para o carregamento do formulário form_task.html, para adicionar uma nova tarefa
@tasks_blueprint.route('/new')
def new_task():
    current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')  
    return render_template('form_task.html', current_time=current_time)

#Função para a formatação dos dados e adição de uma nova tarefa no Redis
@tasks_blueprint.route('/', methods=['POST'])
def add_task():
    task_data = request.form
    new_task = {
        "id": redis_client.llen(REDIS_TASKS_KEY) + 1,  
        "title": task_data['title'],
        "description": task_data['description'],
        "status": 'Pendente',  
        "created_at": task_data['created_at']
    }

    
    redis_client.rpush(REDIS_TASKS_KEY, json.dumps(new_task))

    return redirect(url_for('tasks.list_tasks'))

#Função para carregar as informações de uma tarefa existente no template view_task.html
@tasks_blueprint.route('/<int:task_id>')
def view_task(task_id):
    tasks = redis_client.lrange(REDIS_TASKS_KEY, 0, -1)
    tasks = [json.loads(task) for task in tasks]
    task = next((task for task in tasks if task['id'] == task_id), None)
    return render_template('view_task.html', task=task)

#Função que carrega as infromações da tarefa que será editada no formulário edit_task.html
@tasks_blueprint.route('/<int:task_id>/edit')
def edit_task(task_id):
    tasks = redis_client.lrange(REDIS_TASKS_KEY, 0, -1)
    tasks = [json.loads(task) for task in tasks]
    task = next((task for task in tasks if task['id'] == task_id), None)
    return render_template('edit_task.html', task=task)


#Função que executa o processo de atualizar uma informação da tarefa no Redis 
@tasks_blueprint.route('/<int:task_id>/update', methods=['POST'])
def update_task(task_id):
    task_data = request.form
    tasks = redis_client.lrange(REDIS_TASKS_KEY, 0, -1)
    tasks = [json.loads(task) for task in tasks]
    
    
    updated_task = None
    for i, task in enumerate(tasks):
        if task['id'] == task_id:
            task['title'] = task_data['title']
            task['description'] = task_data['description']
            task['status'] = task_data['status']
            updated_task = task
            redis_client.lset(REDIS_TASKS_KEY, i, json.dumps(updated_task))
            break
    
    return redirect(url_for('tasks.list_tasks'))


#Função que deleta uma tarefa do Redis
@tasks_blueprint.route('/<int:task_id>/delete', methods=['POST'])
def delete_task(task_id):
    tasks = redis_client.lrange(REDIS_TASKS_KEY, 0, -1)
    tasks = [json.loads(task) for task in tasks]
    
    for i, task in enumerate(tasks):
        if task['id'] == task_id:
            redis_client.lrem(REDIS_TASKS_KEY, 1, json.dumps(task))  
            break

    return redirect(url_for('tasks.list_tasks'))
