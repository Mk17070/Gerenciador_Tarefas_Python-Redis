from flask import Flask
from .routes import tasks_blueprint  

def init_app():
    app = Flask(__name__)

    
    app.register_blueprint(tasks_blueprint, url_prefix='/tasks')

    return app
