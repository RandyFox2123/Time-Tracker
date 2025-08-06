
"""
    INICIALIZADOR DE LA APP PRINCIPAL
Este proyecto esta modularizado entre 2 apliciaciones, perfiles y
principal, siendo la segunda el nucleo del proyecto, es por eso que
este __init__.py esta aca y no en la app de perfiles, sirviendo a su
vez como puente principal entre el lanzador del proyecto y las
funcionaliades de las aplicaciones.

* Importamos las variables que contienen los blueprints de cada aplicacion
tanto la app de perfiles como la principal.

* La funcion de inicializador_apps, crea una instancia de Flask en la
variable  app_inicializador y mediante esta se registra los blueprints
de cada app para que puedan ser reconicidas en esta instancia de flask
cargando asi, todo lo que contienen, rutas, vistas, etc.

* El blueprint que contiene todo lo relacionado con la app principal no tendra
ningun prefijo de url al ser el principal, pero perfiles tendra su prefijo
pefiles, y mediante este se accedera a sus vistas, etc.

* Finalmente la funcion de el incializador retornara dicha instancia de flask
con todos los componentes blueprints de las 2 apps ta cargados y funcionando
con todos sus recursos, como vistas, urls, etc. Esto inicializara ambas
aplicaciones y sera vital porque es el resultado de esta inicializacion lo 
que buscara el lanzador para poner en marcha el servidor y ver las vistas
del proyecto.
"""
#Importaciones nesesarias
from flask import Flask

#Importaciones para el funcionamiento de la base de datos
import os
from flask_migrate import Migrate
from . base_datos import db  # Importa db desde el nuevo módulo

#Esto de ca seria para el login
from flask_login import LoginManager, current_user
login_manager = LoginManager()
migrate = Migrate()


from . models import Empresa

def inicializador_apps():
    app_inicializador = Flask(__name__)
    
    #Es para crear la base de datos exactament en la raiz del proyecto
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    db_path = os.path.join(base_dir, 'db_timetracker.sqlite3')
    
    #Clave secreta para cifrar elementos del proyecto, por ejemplo:
    #La seguridad en formularios, el cifrado de datos y firmar cookies de sesion
    app_inicializador.config['SECRET_KEY'] = 'a3f9d2e4b7c8f1a6d9e0b3c7f5a8e2d1'
    app_inicializador.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
    app_inicializador.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    """
    #Aqui estamos inicializando la instancia del proyecto junto con la
    #intancia de sql Alchemy, para poder usarlo como ORM de gestion de la bd
    
    Y tambien estamos integrando migrate, para poder gestionar la bd de la 
    aplicacion con comandos de migracion. flask db init, flask db upgrade, etc.
    """
    db.init_app(app_inicializador)
    migrate.init_app(app_inicializador, db)

    from .views import app_principal_blueprint
    from aplicaciones.perfiles.views import app_perfiles_blueprint
    app_inicializador.register_blueprint(app_principal_blueprint)
    app_inicializador.register_blueprint(app_perfiles_blueprint, url_prefix='/perfiles')

    #En esta parte importamos los modelos del proyecto para evitar errores 
    from . import models
    from aplicaciones.perfiles import models
    
    #Coresponde al login
    login_manager.init_app(app_inicializador)
    login_manager.login_view = 'app_perfiles.login'
    
    #Se usa para obtener el nombre del usaurio en linea en las plantillas
    @app_inicializador.context_processor
    def inject_user():
        #Es para representar tambien la empresa en la plantilla base
        empresa_usada = Empresa.query.filter_by(id_empresa=1).first()
        if current_user.is_authenticated:
            """
                Si el usuario esta autenticado, tomara su nombre
                de lo contrario, asignaremos que sera Sin Usuario.
                
                El proposito de esta funcion es obtener el nombre
                de usuario que accedia al sistema y mostrarlo globalmente
                junto con el tipo de usuario que es, aunque en realidad
                solo lo usara la plantilla base, repartiendo a las demas 
                plantilla para mostrarlo.
                
                juega un papel importante porque en base a el tipo de 
                usuario que proporcione este, funcionara el decorador
                de permiso_superior, el cual bloquea las vistas avanzadas
                a los usuarios comunes. 
            """
            return dict(nombre_usuario=current_user.nombre_perfil, tipo_usuario=current_user.tipo_usuario_id, empresa=empresa_usada)
        
        else:
            return dict(nombre_usuario='Sin Usuario', empresa=empresa_usada)
    
    return app_inicializador
