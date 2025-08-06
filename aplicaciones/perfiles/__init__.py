
#Importaciones
from flask_login import login_user, logout_user, login_required, current_user
from aplicaciones.principal import inicializador_apps
from aplicaciones.perfiles.models import Perfil
from aplicaciones.principal.base_datos import db

from flask import request, redirect, url_for, flash
from flask_login import LoginManager

"""
Nesesitamos usar la funcionalidad login_manager, que se encarga de
todo lo relacionado con la auntenticacion de los perfiles, se lo
colocamos como decorador a la funcion que se encarga de cargar
el perifl e iniciar sesion.
"""
from aplicaciones.principal import login_manager

@login_manager.user_loader
def load_user(user_id):
    #Aqui se consulta la base de datos y devuelve la isntancia del perfil 
    #correspondiente para el proceso de cargado del login
    return Perfil.query.get(int(user_id))
