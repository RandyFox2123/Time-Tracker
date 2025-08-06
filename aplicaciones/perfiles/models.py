
from aplicaciones.principal.base_datos import db

from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from sqlalchemy import Boolean#Para el campo de booleano


#===>Definira el tipo de usuario, si es superior o comun
class Tipo_Perfil(db.Model):
    __tablename__ = 'tipo_perfiles'
    id_tipo_perfil = db.Column(db.Integer, primary_key=True)
    tipo_perfil = db.Column(db.String(150), nullable=True)


#==>Esta es la tabla de los perfiles del sistema
class Perfil(UserMixin, db.Model):
    __tablename__ = 'perfiles'
    id_perfil = db.Column(db.Integer, primary_key=True)
    nombre_perfil = db.Column(db.String(150), unique=True, nullable=False)
    contraseña_perfil = db.Column(db.String(128), nullable=False)
    usuario_activo = db.Column(Boolean, nullable=False, default=True)
    
    tipo_usuario_id = db.Column(db.Integer, db.ForeignKey('tipo_perfiles.id_tipo_perfil'), nullable=False)
    tipo_usuario = db.relationship('Tipo_Perfil', backref='perfiles')


    def establecer_contraseña(self, contraseña):
        self.contraseña_perfil = generate_password_hash(contraseña)
    
    def verificar_contraseña(self, contraseña):
        return check_password_hash(self.contraseña_perfil, contraseña)

    def get_id(self):
        return str(self.id_perfil)
    
    
    
    
