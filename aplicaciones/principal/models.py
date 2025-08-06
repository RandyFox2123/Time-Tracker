
"""
    MODELOS DE LA APLICACION 
Estos son los modelos centrales de la aplicacion principal       
"""
from . base_datos import db
from sqlalchemy import Boolean#Para el campo de booleano

class Empleado(db.Model):
    __tablename__ = 'empleados'
    cedula = db.Column(db.Integer, primary_key=True, unique=True, nullable=False)
    nombres = db.Column(db.String(250), nullable=False)
    apellidos = db.Column(db.String(250), nullable=False)
    empleado_activo = db.Column(Boolean, nullable=False, default=True)
    
    #Aqui estoy defieniendo la relacion del empleado con la empresa
    empresa_perteneciente = db.Column(db.Integer, db.ForeignKey('empresas.id_empresa'), nullable=False)
    empresa_relacion = db.relationship('Empresa', backref=db.backref('empleados', lazy=True))
    
    def __repr__(self):
        return f'Empleado({self.nombres}, {self.apellidos})'    
    

class Empresa(db.Model):
    __tablename__ = 'empresas'
    id_empresa = db.Column(db.Integer, primary_key=True)
    desc_empresa = db.Column(db.String(500), nullable=False)
    empresa_activa = db.Column(Boolean, nullable=False, default=True)
    
    def __repr__(self):
        return f'Empresa({self.desc_empresa})'


class Registro(db.Model):
    __tablename__ = 'registros'
    id_registro = db.Column(db.Integer, primary_key=True)
    cedula = db.Column(db.Integer, nullable=True)
    nombres = db.Column(db.String(250), nullable=True)
    apellidos = db.Column(db.String(250), nullable=True)
    hora_entrada = db.Column(db.Time, nullable=True)
    hora_salida = db.Column(db.Time, nullable=True)
    fecha_registro = db.Column(db.Date, nullable=False)
    
    #Aqui estoy defieniendo la relacion del empleado con la empresa
    empresa_perteneciente = db.Column(db.Integer, db.ForeignKey('empresas.id_empresa'), nullable=False)
    
    empresa_relacion = db.relationship('Empresa', backref=db.backref('registros', lazy=True))

    def __repr__(self):
        return f'Registro({self.cedula}, {self.fecha_registro})'
    
    

    
    
        