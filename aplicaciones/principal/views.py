
"""
    VIEWS.PY DE LA APP PRINCIPAL
    
Este archivo tendra configuraciones relacioandas con las vistas que tendra
esta aplicacion, este proyecto lo modularizaremos, asi nesesitamos usar
la funcionalidad de Blueprint.

Esta funcionalidad nos permite modularizar de manera independiente nuestras
aplicaciones, de esta forma las podemos gestionar de manera independiente
pudiendo tener incluso sus propios archivos estaticos, etc.

Por lo tanto de la libreria de Flask importaremos el metodo Blueprint, y 
en una variable guardaremos una instancia de este, tendra 2 argumentos
el nombre que le daremos a esta app y el metodo magico __name__, de esta
forma flask lo podra reconocer como un modulo independiente.

Ya lo demas seran las vistas que tendra esta aplicacion, esta estructura
se aplicara tambien en la aplicacion de perfiles.
"""

#1===> IMPORTACIONES NESESARIAS
from flask import Blueprint, render_template, request, redirect, url_for, Response,  make_response
from flask_login import login_required, current_user
from aplicaciones.principal.base_datos import db 
from werkzeug.exceptions import HTTPException
from datetime import datetime, date#Lo uso para operar con las fechas
from openpyxl import Workbook#es para el generado de registros en exel
from io import BytesIO


#Y aqui los modelos para gestionar operaciones en bases de datos
from .models import Registro, Empleado, Empresa
#Sera para la paginacion
from sqlalchemy import or_


#Modularaizacion de la app principal con blueprint
app_principal_blueprint = Blueprint('app_principal', __name__)


#Importamos wraps para construir eld ecorador de manejo de errores
from functools import wraps


#Mensajes auxiliares
mensaje_error = None
sin_permiso = 'Lo sentimos, pero no tienes permiso para este acceso.'
error_general = 'Ha ocurrido un error inesperado.'
no_encontrado = 'El recurso solicitado no fue encontrado.'

#Se usa para manejar diferentes contextos de errores en las vistas, con raise
class Error_Contexto(Exception):
    pass



#===>FUNCION QUE MANEJA LOS ERRORES A MODO DE DECORADOR
def manejo_errores(vista_recibida):
    @wraps(vista_recibida)
    def wrapper(*args, **kwargs):
        #Intentamos retornar la vista recibida sin problemas
        try:
            return vista_recibida(*args, **kwargs)
        
        
        #Sirve para manejar los errores HTTP generados de Flask    
        except HTTPException as http_error:
            if http_error.code == 404:#Para recursos no encontrados
                mensaje_error = no_encontrado
                print(f'El recurso solicitado no fue encontrado')
                return render_template('aviso.html', error_obtenido=mensaje_error)
            
            else:
                mensaje_error = 'Lo sentimos pero hubo un error interno'
                return render_template('aviso.html', error_obtenido=mensaje_error)
        
        #==>Errores de contexto general
        except Exception as error_recibido:
            """
                Si el error es obtenido es isntancia de la
                clase personaliza para errores Error_Contexto
                significa que es un error que manejamos a 
                proposito en las vistas dependiendo de la situacion
                para notificarle al usuario sobre lo que ha pasado
                en la vista de avisos.
            """
            if isinstance(error_recibido, Error_Contexto):
                mensaje_error = str(error_recibido)
                print(f'{mensaje_error}')
                
                return render_template('aviso.html', error_obtenido=mensaje_error)
            
            else:
                """
                De lo contrario, estariamos ante un error 
                desconocido, por lo tanto al usuario le 
                mostramos la vista de error general que le
                indicaa que surgio un inconveniente y por
                detras podremos evaluar de manera tecnica
                de que error se trata exactamente.
                """
                mensaje_error = error_general
                print(f'Ha ocurrido un error: {error_recibido}')
        
                return render_template('aviso.html', error_obtenido=mensaje_error)
            
    #Finalmente retornamos el resultado del wrapper
    return wrapper



def permiso_superior(vista_recibida):
    """
        Evaluara que tipo de usuario intena acceder a las
        vistas avanzadas, si es 1 "Superior" podra acceder
        de lo contrario se le caera el acceso, retornandole
        un mensaje que le avisara que su usuario no tiene
        permiso.
    """
    @wraps(vista_recibida)
    def wrapper(*args, **kwargs):
        try:
            tipo_usuario = current_user.tipo_usuario_id
            if tipo_usuario == 1:
                return vista_recibida(*args, **kwargs)
            else:
                raise Error_Contexto('Lo sentimos, pero tu usuario no tiene permiso para este acceso.')

        except Error_Contexto as mensaje_error:
            return render_template('aviso.html', error_obtenido=mensaje_error)
    return wrapper    
            
            
            
            
#2===> VISTAS DE LA APP PRINCIPAL
@manejo_errores
@app_principal_blueprint.route('/')
def index():
    return render_template('index.html')

@app_principal_blueprint.route('/avanzados')
@manejo_errores
@permiso_superior
@login_required
def avanzado():
    return render_template('avanzado.html')

@app_principal_blueprint.route('/invitados')
@manejo_errores
@login_required
def invitados():
    return render_template('invitado.html')



#===>VISTAS PRINCIPALES
@app_principal_blueprint.route('/panel_principal')
@manejo_errores
@login_required
def panel_principal():
    """    
    Esta vista es la principal de la aplicacion, y se encarga de mostrar en 
    una tabla los empleados que ya han sido registrados, ademas de usar filtros
    y paginacion para navegar entre los registros, y para que funcione hay que
    recoger y adpatar los datos, cada sesion tendra su explicacion resumida.
    """   
    #Recoleccion de los Datos 
    cedula = request.args.get('cedula', type=str)
    nombres = request.args.get('nombres', type=str)
    apellidos = request.args.get('apellidos', type=str)
    fecha = request.args.get('fecha', type=str)
    
    #Estos de aca estan relacionados a la paginacion, 
    #numero de registros por pagina y la pagina recibida en int
    pagina = request.args.get('pagina', 1, type=int)
    registros_por_pagina = 8

    #Aqui iniciamos la consulta a la base de datos en base al modelo
    #Especificado y esta se vera afectada por los filtros.
    query = Registro.query
    if cedula:
        query = query.filter(Registro.cedula.ilike(f"%{cedula}%"))
    if nombres:
        query = query.filter(Registro.nombres.ilike(f"%{nombres}%"))
    if apellidos:
        query = query.filter(Registro.apellidos.ilike(f"%{apellidos}%"))
    if fecha:
        query = query.filter(Registro.fecha_registro == fecha)
        
        
    #Esta parte es muy importante, porque ordenamos los registros por fecha
    #y id decendientes, asi se mostraran de primero los registros mas recientes
    # y al usuario se la hara mas facil encontrarlos
    query = query.order_by(Registro.fecha_registro.desc(), Registro.id_registro.desc())    

    #Aqui se prepara la paginacion, recibiendo el numero d epagina solicitado
    #la cantidad de registros por pagina y con error_out=False, evitamos lanzar
    #error si la pagina no existe, devlviendo una pagina vacia en su lugar.
    paginado = query.paginate(page=pagina, per_page=registros_por_pagina, error_out=False)

    #Extrae los parametros de de la consulta d esolicitud de HTTP y los 
    # convertimos a diccionario, tambien eliminamos y si el parametro pagina 
    # existe, lo elimina y devuelve su valor,, retornando none para evitar errores
    filtros = request.args.to_dict()
    filtros.pop('pagina', None)

    #Y finalmente pasamos todos los datos ya listos a la plantilla
    return render_template('panel_principal.html', registros=paginado.items, paginacion=paginado, filtros=filtros)




#===>VISTAS DE LA GESTION DE EMPLEADOS
@app_principal_blueprint.route('/gestion_empleados')
@manejo_errores
@permiso_superior
@login_required
def gestion_empleados():
    """    
    Esta vista es donde se gestonaran los empleados, mostrara los empleados
    disponibles en un panel, donde el usuario Superior que es el unico que
    tiene acceso, podra modificar, desactivar e incluso borrar los empleados
    estaba basada en la vista del panel principal.
    """   
    #Recoleccion de los Datos 
    cedula = request.args.get('cedula_empleado', type=str)
    nombres = request.args.get('nombres_empleado', type=str)
    apellidos = request.args.get('apellidos_empleado', type=str)
    
    #Estos de aca estan relacionados a la paginacion, 
    #numero de registros por pagina y la pagina recibida en int
    pagina = request.args.get('pagina', 1, type=int)
    registros_por_pagina = 8

    #Aqui iniciamos la consulta a la base de datos en base al modelo
    #Especificado y esta se vera afectada por los filtros.
    query = Empleado.query
    if cedula:
        query = query.filter(Empleado.cedula.ilike(f"%{cedula}%"))
    if nombres:
        query = query.filter(Empleado.nombres.ilike(f"%{nombres}%"))
    if apellidos:
        query = query.filter(Empleado.apellidos.ilike(f"%{apellidos}%"))
        
        
    #Aqui ordenamos apra que se filtren solo los empleados acivos y se ordene
    #por orden alfabetico los nombres de los empelados
    query = query.filter(Empleado.empleado_activo == True).order_by(Empleado.nombres)  

    #Aqui se prepara la paginacion, recibiendo el numero d epagina solicitado
    #la cantidad de registros por pagina y con error_out=False, evitamos lanzar
    #error si la pagina no existe, devlviendo una pagina vacia en su lugar.
    paginado = query.paginate(page=pagina, per_page=registros_por_pagina, error_out=False)

    #Extrae los parametros de de la consulta d esolicitud de HTTP y los 
    #convertimos a diccionario, tambien eliminamos y si el parametro pagina 
    #existe, lo elimina y devuelve su valor,, retornando none para evitar errores
    filtros = request.args.to_dict()
    filtros.pop('pagina', None)

    #Y finalmente pasamos todos los datos ya listos a la plantilla
    return render_template('gestion_empleados.html', empleados=paginado.items, paginacion=paginado, filtros=filtros)



#Esta vista es para desactivar los empleados
@app_principal_blueprint.route('/desactivar_empleado/<int:cedula>', methods=['POST'])
@manejo_errores
@login_required
@permiso_superior
def desactivar_empleado(cedula):
    """
    Simplemente al recibir la solicitud por POST,
    cambiara el estado del empleado que tenga esa
    cedula a desactivado
    """
    #Aqui buscamos el empleado que coincida con esta cedula
    empleado = Empleado.query.filter_by(cedula=cedula).first()
    
    #Y si lo encontramos, cambiamos su estado y lo guardamos
    if empleado:
        empleado.empleado_activo = False
        db.session.commit()  
    else:
        raise Error_Contexto('El empelado no fue encontrado este para desactivar.')
        
    return redirect(url_for('app_principal.gestion_empleados'))


#Cone sta vista borraremos a los empelados
@app_principal_blueprint.route('/borrar_empleado/<int:cedula>', methods=['POST'])
@manejo_errores
@login_required
@permiso_superior
def borrar_empleado(cedula):
    #Borrara el empelado que coincida con la cedula recibida
    #De lo contrario arrojara recurso no encontrado
    empleado = Empleado.query.get_or_404(cedula)
    db.session.delete(empleado)
    db.session.commit()
        
    return redirect(url_for('app_principal.gestion_empleados'))


#Estas son las vistas para crear un empelado y guardarlo
@app_principal_blueprint.route('/crear_empleado/', methods=['POST', 'GET'])
@manejo_errores
@login_required
@permiso_superior
def crear_empleado():
    #Nesesitamos traernos las empresas
    empresas = Empresa.query.filter(Empresa.id_empresa != 2).all()
    mensaje_validacion = None
    
    if request.method == 'GET':
        #Se esta accediendo al formulario para crear un empleado.
        return render_template('crear_empleado.html', empresas=empresas)
    
    elif request.method == 'POST':
        #Metodo POST, el usuario a enviado un
        #nuevo empleado para guardar
        
        #Hacemos la recoleccion de datos del nuevo empleado 
        #enviado por el usuario a travez del formulario
        cedula = request.form.get('empleado_cedula', '')
        nombres = request.form.get('empleado_nombres', '')
        apellidos = request.form.get('empleado_apellidos', '')
        
        estado = request.form.get('empleado_estado', '')
        if estado == 'True':
            estado = True
        else:
            estado = False    
            
        empresa = request.form.get('empleado_empresa', '')
        
        
        #Verificamos si ya existe un empleado con esta esta cedula
        if Empleado.query.filter_by(cedula=cedula).first():
            print(f'Ya existe un empleado con la cedula {cedula}')
            mensaje_validacion = f'Ya existe un empleado con la cedula {cedula}'
            
            return render_template('crear_empleado.html', mensaje=mensaje_validacion, empresas=empresas)
        
        #Y si no existe, procedemos acrearlo
        else:
            # Crear nuevo empleado
            nuevo_empleado = Empleado(
                cedula=int(cedula),
                nombres=nombres,
                apellidos=apellidos,
                empresa_perteneciente=int(empresa),
                empleado_activo=estado
            )
            
            #Ya que defini la base del usuario nuevo a crear, intentaremos
            #crearlo
            try:
                db.session.add(nuevo_empleado)
                db.session.commit()
                
                mensaje_validacion = f'El empleado {nombres} fue creado con exito.'
                return render_template('crear_empleado.html', mensaje=mensaje_validacion, empresas=empresas)
            
            except Exception as error_obtenido:
                """
                Este metodo servira para revertir operaciones pendientes
                en las sesion del usuario, util en caso de que surgan errores
                por ejemplo al crear un empleado, dejando la sesion en un 
                estado limpio
                """
                db.session.rollback()
                print(f'{error_obtenido}')
                raise Error_Contexto('Hubo un error al crear el empleado.')
    
    else:
        raise Error_Contexto('Metodo de operacion no permitido.')        
    


#Esta es la vista para editar un empleado
@app_principal_blueprint.route('/editar_empleado/<int:cedula>', methods=['GET', 'POST'])
@manejo_errores
@login_required
@permiso_superior
def editar_empleado(cedula):
    """
    En esta parte del codigo intetaremos buscaar al empleado
    con la cedula que rrecibimos, si lo conseguimos continuaremos
    la edicion, pero si no hay un empleado con esta cedula, lazaremos
    un error indicandolo.
    """
    empresas = Empresa.query.filter(Empresa.id_empresa != 2).all()
    empleado = Empleado.query.filter_by(cedula=cedula).first()
    if not empleado:
        raise Error_Contexto('Lo sentimos, pero el empleado que intentas editar no fue encontrado.')
    
    #Si la vista esta siendo consultada por POST
    if request.method == 'POST':
        #1==> Aqui recogemos los datos del envio
        nombres_edicion = request.form.get('empleado_nombres', '')
        apellidos_edicion = request.form.get('empleado_apellidos', '')
        
        estado_edicion = request.form.get('empleado_estado', '')
        if estado_edicion == 'True':
            estado_edicion = True
        else:
            estado_edicion = False    
        empresa_edicion = request.form.get('empleado_empresa', '')
        empresa_edicion = int(empresa_edicion)
        
        
        #2==> Luego aca actualizamos los datos de la edicion con los nuevos
        empleado.nombres = nombres_edicion
        empleado.apellidos = apellidos_edicion
        empleado.empleado_activo = estado_edicion
        empleado.empresa_perteneciente = empresa_edicion

        #3==> aqui intentamos llevar al cabo el guardado de la edicion
        try:
            db.session.commit()
            return redirect(url_for('app_principal.gestion_empleados'))
        
        except Exception as error_obtenido:
            """
                En caso de error, este metodo servira para revertir operaciones
                pendientes en las sesion del usuario, util en caso de que 
                surgan errores por ejemplo al crear un empleado, dejando la
                sesion en un estado limpio
            """
            db.session.rollback()
            print(f'{error_obtenido}')
            raise Error_Contexto('Hubo un error al editar el empleado.')
    
    elif request.method == 'GET':
        #Se esta intentando acceder a la vista de edicion
        #del empleado pra hacer cambios.
        return render_template('editar_empleado.html', empleado=empleado, empresas=empresas)
    
    else:
        raise Error_Contexto('Metodo de operacion no permitido.')  
    
    

#Y esta ser ala vista de los empelados desactivados
@app_principal_blueprint.route('/empleados_desactivados')
@manejo_errores
@permiso_superior
@login_required
def empleados_desactivados():
    """    
    Esta vista solo servira para mostrar solo aquellos empelados 
    que estan desactivados y en ella, poder activarlos o borrarlos
    """   
    #Recoleccion de los Datos 
    cedula = request.args.get('cedula_empleado', type=str)
    nombres = request.args.get('nombres_empleado', type=str)
    apellidos = request.args.get('apellidos_empleado', type=str)
    
    #Estos de aca estan relacionados a la paginacion, 
    #numero de registros por pagina y la pagina recibida en int
    pagina = request.args.get('pagina', 1, type=int)
    registros_por_pagina = 8

    #Aqui iniciamos la consulta a la base de datos en base al modelo
    #Especificado y esta se vera afectada por los filtros.
    query = Empleado.query
    if cedula:
        query = query.filter(Empleado.cedula.ilike(f"%{cedula}%"))
    if nombres:
        query = query.filter(Empleado.nombres.ilike(f"%{nombres}%"))
    if apellidos:
        query = query.filter(Empleado.apellidos.ilike(f"%{apellidos}%"))
        
        
    #Aqui ordenamos apra que se filtren solo los empleados inactivos y se ordene
    #por orden alfabetico los nombres de los empelados
    query = query.filter(Empleado.empleado_activo == False).order_by(Empleado.nombres)  

    #Aqui se prepara la paginacion, recibiendo el numero d epagina solicitado
    #la cantidad de registros por pagina y con error_out=False, evitamos lanzar
    #error si la pagina no existe, devlviendo una pagina vacia en su lugar.
    paginado = query.paginate(page=pagina, per_page=registros_por_pagina, error_out=False)

    #Extrae los parametros de de la consulta d esolicitud de HTTP y los 
    # convertimos a diccionario, tambien eliminamos y si el parametro pagina 
    # existe, lo elimina y devuelve su valor,, retornando none para evitar errores
    filtros = request.args.to_dict()
    filtros.pop('pagina', None)

    #Y finalmente pasamos todos los datos ya listos a la plantilla
    return render_template('empleados_desactivados.html', empleados=paginado.items, paginacion=paginado, filtros=filtros)      



#Esta vista es para activar los empleados
@app_principal_blueprint.route('/acivar_empleado/<int:cedula>', methods=['POST'])
@manejo_errores
@login_required
@permiso_superior
def activar_empleado(cedula):
    """
    Simplemente al recibir la solicitud por POST,
    cambiara el estado del empleado que tenga esa
    cedula a activado
    """
    #Aqui buscamos el empleado que coincida con esta cedula
    empleado = Empleado.query.filter_by(cedula=cedula).first()
    
    #Y si lo encontramos, cambiamos su estado y lo guardamos
    if empleado:
        empleado.empleado_activo = True
        db.session.commit()  
    else:
        raise Error_Contexto('El empelado no fue encontrado este para desactivar.')
        
    return redirect(url_for('app_principal.empleados_desactivados'))



#===>VISTAS RELCIONADAS CON LA GESTIOND DE EMPRESA
@app_principal_blueprint.route('/nombre_empresa/', methods=['GET', 'POST'])
@manejo_errores
@login_required
@permiso_superior
def nombre_empresa():
    """
    El proposito de esta vista es solamente cambiar el nombre de
    la empresa en la cual se basa el proyecto, para que el usuario
    la ajuste segun como se llame la empresa donde trabaja.
    """
    #Traera la empresa que usa el proyecto, la cual tiene el id 1
    empresa_usada = Empresa.query.filter_by(id_empresa=1).first()
    if request.method == "GET":
        return render_template('nombre_empresa.html', empresa=empresa_usada)
    
    else:
        nombre_empresa = request.form.get('nombre_empresa', '')        
        empresa_usada.desc_empresa = nombre_empresa
        try:
            db.session.commit()
            return redirect(url_for('app_principal.avanzado'))
        
        except Exception as error_obtenido:
            db.session.rollback()
            print(f'{error_obtenido}')
            raise Error_Contexto('Hubo un error al colocar nombre a la empresa.')
    


#===>VISTAS RELACIONADOS A LOS REGISTROS

#Esta es para crear un registro
@app_principal_blueprint.route('/nuevo_registro', methods=['POST'])
@login_required
@manejo_errores
def crear_registro():
    if request.method == 'POST':
        cedula_recibida = request.form.get('cedula_empleado_llegada')
        cedula_recibida = int(cedula_recibida)
        empleado = Empleado.query.filter_by(cedula=int(cedula_recibida)).first()
        
        if not empleado:
            raise Error_Contexto(f'No hay ningun empleado con la cedula: {cedula_recibida}.')

        if empleado.empleado_activo is False:
            raise Error_Contexto(f'El empleado con la cedula: {cedula_recibida} esta desactivado.')
        

        
        nuevo_registro = Registro(
            cedula=empleado.cedula,
            nombres=empleado.nombres,
            apellidos=empleado.apellidos,
            hora_entrada=datetime.now().replace(microsecond=0).time(),
            hora_salida=None,
            fecha_registro=date.today(),
            empresa_perteneciente=empleado.empresa_perteneciente
        )
        
        try:
            db.session.add(nuevo_registro)
            db.session.commit()
            print('Registro de llegada creado correctamente')
            return redirect(url_for('app_principal.panel_principal'))
        
        
        except Exception as error_recibido:
            db.session.rollback()
            print(f'Ha ocurrido un error al intentar guardar el registro:\n{error_recibido}')
            
            raise Error_Contexto('Ha ocurrido un error al intentar crear el registro')  
        

#Esta es para ver un registro
@app_principal_blueprint.route('/ver_registro/<int:id_registro>', methods=['GET'])
@login_required
@manejo_errores
def ver_registro(id_registro):
    registro = Registro.query.filter_by(id_registro=id_registro).first()
        
    return render_template('ver_registro.html', registro_consultado=registro)


#Vista de editar registro
@app_principal_blueprint.route('/editar_registro/<int:id_registro>', methods=['GET', 'POST'])
@login_required
def editar_registro(id_registro):
    # Antes que nada, ubicamos el registro que vamos a editar
    registro = Registro.query.filter_by(id_registro=id_registro).first()
    
    # Y si no lo encontramos, lanzamos un error
    if not registro:
        raise Error_Contexto('Lo sentimos, pero el registro que intentas editar no fue encontrado.')
        
    if request.method == "GET":
        # Preparar los valores en formato correcto para los inputs
        if registro.hora_entrada:
            hora_entrada_str = registro.hora_entrada.strftime('%H:%M')
        else:
            hora_entrada_str = ''

        if registro.hora_salida:
            hora_salida_str = registro.hora_salida.strftime('%H:%M')
        else:
            hora_salida_str = ''

        if registro.fecha_registro:
            fecha_str = registro.fecha_registro.strftime('%Y-%m-%d')
        else:
            fecha_str = ''

        return render_template(
            'editar_registro.html',
            registro_consultado=registro,
            hora_entrada_str=hora_entrada_str,
            hora_salida_str=hora_salida_str,
            fecha_str=fecha_str
        )
    else:
        # Recoger los datos del formulario
        registro_edicion_cedula = request.form.get('cedula', '')
        registro_edicion_nombres = request.form.get('nombres', '')
        registro_edicion_apellidos = request.form.get('apellidos', '')
        registro_hora_entrada = request.form.get('hora_entrada', '')
        registro_hora_salida = request.form.get('hora_salida', '')
        registro_edicion_fecha = request.form.get('fecha', '')
        registro_empresa_edicion = request.form.get('empresa', '')
        
        if registro_empresa_edicion != '':
            registro_empresa_edicion = int(registro_empresa_edicion)
                

        # Convertir hora_entrada
        if registro_hora_entrada:
            try:
                hora_entrada_obj = datetime.strptime(registro_hora_entrada, '%H:%M').time()
            except ValueError:
                hora_entrada_obj = None
        else:
            hora_entrada_obj = None

        # Convertir hora_salida
        if registro_hora_salida:
            try:
                hora_salida_obj = datetime.strptime(registro_hora_salida, '%H:%M').time()
            except ValueError:
                hora_salida_obj = None
        else:
            hora_salida_obj = None

        # Convertir fecha
        if registro_edicion_fecha:
            try:
                fecha_obj = datetime.strptime(registro_edicion_fecha, '%Y-%m-%d').date()
            except ValueError:
                fecha_obj = None
        else:
            fecha_obj = None

        # Actualizar los campos del registro
        registro.cedula = registro_edicion_cedula
        registro.nombres = registro_edicion_nombres
        registro.apellidos = registro_edicion_apellidos
        registro.hora_entrada = hora_entrada_obj
        registro.hora_salida = hora_salida_obj
        registro.fecha_registro = fecha_obj
        registro.empresa_perteneciente = registro_empresa_edicion

        # Guardar cambios en la base de datos
        try:
            db.session.commit()
            return redirect(url_for('app_principal.panel_principal'))
        
        except Exception as error_obtenido:
            db.session.rollback()
            print(f'{error_obtenido}')
            raise Error_Contexto('Hubo un error al editar el registro.')
        
        
#Cone sta vista borraremos a los empelados
@app_principal_blueprint.route('/borrar_registro/<int:id_registro>', methods=['POST'])
@manejo_errores
@login_required
@permiso_superior
def borrar_registro(id_registro):
    #Borrara el empelado que coincida con la cedula recibida
    #De lo contrario arrojara recurso no encontrado
    registro = Registro.query.get_or_404(id_registro)
    db.session.delete(registro)
    db.session.commit()
        
    return redirect(url_for('app_principal.panel_principal'))  





#Esta es para crear un registro
@app_principal_blueprint.route('/registrar_invitado', methods=['POST'])
@login_required
@manejo_errores
def registrar_invitado():
    if request.method == 'POST':
            # Recoger los datos del formulario
            registro_invitado_cedula = request.form.get('cedula', '')
            registro_invitado_nombres = request.form.get('nombres', '')
            registro_invitado_apellidos = request.form.get('apellidos', '')
            registro_hora_entrada = request.form.get('hora_entrada', '')
            registro_hora_salida = request.form.get('hora_salida', '')
            registro_invitado_fecha = request.form.get('fecha', '')
            
            
            #Por ser datos de tipo tiempo hay que hacerle converciones antes de gaurdarlos en la BD
            if registro_hora_entrada:
                try:
                    hora_entrada_obj = datetime.strptime(registro_hora_entrada, '%H:%M').time()
                except ValueError:
                    hora_entrada_obj = None
            else:
                hora_entrada_obj = None

            
            if registro_hora_salida:
                try:
                    hora_salida_obj = datetime.strptime(registro_hora_salida, '%H:%M').time()
                except ValueError:
                    hora_salida_obj = None
            else:
                hora_salida_obj = None

            if registro_invitado_fecha:
                try:
                    fecha_obj = datetime.strptime(registro_invitado_fecha, '%Y-%m-%d').date()
                except ValueError:
                    fecha_obj = date.today()
            else:
                fecha_obj = date.today()
        
            #Aqui intentamos crear el registro de invitado
            nuevo_registro = Registro(
                cedula=registro_invitado_cedula,
                nombres=registro_invitado_nombres,
                apellidos=registro_invitado_apellidos,
                hora_entrada=hora_entrada_obj,
                hora_salida=hora_salida_obj,
                fecha_registro=fecha_obj,
                empresa_perteneciente=2
            )   
            
            #Es apra Guardar cambios en la base de datos
            try:
                db.session.add(nuevo_registro) 
                db.session.commit()
                return redirect(url_for('app_principal.panel_principal'))
        
            except Exception as error_obtenido:
                db.session.rollback()
                print(f'{error_obtenido}')
                raise Error_Contexto(f'Hubo un error al registrar el invitado:\n{error_obtenido}')






@app_principal_blueprint.route('/exportar_excel')
@manejo_errores
@permiso_superior
@login_required
def exportar_excel():
    # Recoger filtros desde los parámetros GET
    cedula = request.args.get('cedula', '', type=str)
    nombres = request.args.get('nombres', '', type=str)
    apellidos = request.args.get('apellidos', '', type=str)
    fecha = request.args.get('fecha', '', type=str)

    # Consulta base
    query = Registro.query

    # Aplicar filtros
    if cedula:
        query = query.filter(Registro.cedula.ilike(f"%{cedula}%"))
    if nombres:
        query = query.filter(Registro.nombres.ilike(f"%{nombres}%"))
    if apellidos:
        query = query.filter(Registro.apellidos.ilike(f"%{apellidos}%"))
    if fecha:
        query = query.filter(Registro.fecha_registro == fecha)

    # Orden ascendente para que los más recientes queden al final
    query = query.order_by(Registro.fecha_registro.asc(), Registro.id_registro.asc())

    registros = query.all()

    #Crear libro de Excel en memoria
    wb = Workbook()
    ws = wb.active

    # Encabezados
    ws['A1'] = 'CEDULA'
    ws['B1'] = 'NOMBRE'
    ws['C1'] = 'APELLIDOS'
    ws['D1'] = 'HORA ENTRADA'
    ws['E1'] = 'HORA SALIDA'
    ws['F1'] = 'FECHA'
    ws['G1'] = 'EMPRESA'

    def formato_12h(hora_recibida):
        return hora_recibida.strftime("%I:%M %p") if hora_recibida else ""

    fila = 2
    for reg in registros:
        ws[f'A{fila}'] = reg.cedula
        ws[f'B{fila}'] = reg.nombres
        ws[f'C{fila}'] = reg.apellidos
        ws[f'D{fila}'] = formato_12h(reg.hora_entrada)
        ws[f'E{fila}'] = formato_12h(reg.hora_salida)
        if reg.fecha_registro:
            ws[f'F{fila}'] = reg.fecha_registro.strftime("%d-%m-%Y")
        else:
            ws[f'F{fila}'] = ''
        if reg.empresa_relacion:
            ws[f'G{fila}'] = reg.empresa_relacion.desc_empresa
        else:
            ws[f'G{fila}'] = ''
        fila += 1

    # Guardar en un flujo de bytes
    output = BytesIO()
    wb.save(output)
    output.seek(0)

    # Crear respuesta
    response = make_response(output.read())
    response.headers['Content-Disposition'] = 'attachment; filename=Registros.xlsx'
    response.mimetype = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    return response