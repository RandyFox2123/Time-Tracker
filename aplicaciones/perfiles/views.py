
"""
    VIEWS.PY APP PERFILES
Contiene las configuraciones relacionadas al funcionamiento de 
las vistas de dicha aplicacion.    
"""

#===> IMPORTACIONES NESESARIAS
from flask import Blueprint, render_template
from flask import Blueprint, request, render_template, redirect, url_for, flash
from flask_login import login_required, login_user, logout_user, current_user
from aplicaciones.principal.base_datos import db 
from aplicaciones.perfiles.models import Perfil, Tipo_Perfil
from aplicaciones.principal.views import Error_Contexto, manejo_errores, permiso_superior

#===>Modularaizacion de la app perfiles con blueprint 
app_perfiles_blueprint = Blueprint('app_perfiles', __name__)


#===>VISTA DEL LOGIN DONDE EL USUARIO INGRESA LAS CREDENCIALES
@app_perfiles_blueprint.route('/login', methods=['GET', 'POST'])
@manejo_errores
def login():
    mensaje_validacion = None
    
    if request.method == 'POST':
        """
            ACCESO POR POST
        Significa que el usuario a enviado unas credenciales a travez
        del formulario para intentar acceder al sistema.    
        """
        #Capturamos las credenciales enviadas por el usuario
        nombre = request.form['nombre_perfil']
        contraseña = request.form['contraseña_perfil']
        
        #Buscamos el usuario para comprobar que exista
        usuario = Perfil.query.filter_by(nombre_perfil=nombre).first()

        #1==El usuario existe
        if usuario:

            #Pero la contraseña es invalida
            if usuario.verificar_contraseña(contraseña) == False:
                print('El usuario existe, pero la conttrasena es invalida')
                mensaje_validacion = f'El usuario existe, pero la contraseña es invalida.'
                return render_template('login.html', mensaje_validacion=mensaje_validacion)

            #Pero el usuario esta desactivado
            if usuario.usuario_activo is False:
                print('Este usuario esta desactivado')
                mensaje_validacion = f'Este usuario esta desactivado, debe pedirle a un usuario superior que lo active.'
                return render_template('login.html', mensaje_validacion=mensaje_validacion)

            login_user(usuario)
            print(f'Acceso concedido, usuario: {usuario}')
    
            #Inicia la seccion del perfil cayendo en la vista principal del panel
            return redirect(url_for('app_principal.panel_principal'))

    
        #2==El usuario introducido no existe
        else:
            print('El usuario introducido no existe')
            mensaje_validacion = f'El usuario introducido no existe.'
            return render_template('login.html', mensaje_validacion=mensaje_validacion)
    
    elif request.method == 'GET':
        """
            ACCESO POR GET
        Si esta vista se accede por get, significa que el usuario
        esta entrando para empezar a poner sus credenciales y aun no
        envia nada    
        """ 
        return render_template('login.html')  
    
    
    else:
        """
            ACCESO INVALIDO
        Si desde la vista no se accede ni por GET ni por POST
        caera aqui y no accedera al proyecot por medidas de 
        seguridad    
        """ 
        raise Error_Contexto('El metodo de acceso es invalido.')
            



#===>VISTA DEL CIERRE DE SESION DEL USUARIO
@app_perfiles_blueprint.route('/logout')
@manejo_errores
@login_required
def logout():
    #Simplemente cerrara la sesion del usuario
    logout_user()
    print('Se ha cerrado la seccion corectamente.')
    
    return redirect(url_for('app_perfiles.login'))



#===>VISTA DE CRACION DE PERFIL DE USUARIO
@app_perfiles_blueprint.route('/registrarse', methods=['GET', 'POST'])
@login_required
@manejo_errores
@permiso_superior
def registrarse():
    #Usaremos todos los tipos de perfil para el formulario de creacion
    #Tambien colocaremos la variable que gestionara los mensaje de validacion
    tipos_perfiles = Tipo_Perfil.query.all()
    mensaje_validacion = None
        
    if request.method == 'POST':
        """
            ACCESO POR POST
        Si se visita la vista desde el metodo POST, quiere decir
        que se ha enviado el formulario y se esta intenando crear 
        un perfil
        """
        
        #Recoleccion de datos enviados a trves del formulario
        nombre = request.form['nombre_perfil']
        contraseña = request.form['contraseña_perfil']
        contraseña2 = request.form['contraseña_perfil2']
        
        estado = request.form['estado_perfil']
        if estado == 'True':
            estado = True
        else:
            estado = False
                
        tipo_usuario_id = request.form['tipo_usuario_id']
        
        
        #1=Comprobamos si las contrasenas son iguales
        if contraseña != contraseña2:
            #Si las contrasenas no coinciden no se creara el perfil
            mensaje_validacion = f'Las contraseñas no coinciden.'
            
            return render_template('registrarse.html', mensaje_validacion=mensaje_validacion, tipos=tipos_perfiles)
        
        
        #2=Comprobamos si el usuario ya existe
        elif Perfil.query.filter_by(nombre_perfil=nombre).first():
            print(f'El perfil {nombre} ya existe')
            mensaje_validacion = f'El perfil {nombre} ya existe.'
            
            return render_template('registrarse.html', mensaje_validacion=mensaje_validacion, tipos=tipos_perfiles)
        
        #3=Si las contrasenas coinciden y el nombre de usuario no existe, crea el perfil
        else:
            nuevo_usuario = Perfil(
                nombre_perfil=nombre,
                tipo_usuario_id=tipo_usuario_id,
                usuario_activo = estado
            )
            nuevo_usuario.establecer_contraseña(contraseña)
            db.session.add(nuevo_usuario)
            db.session.commit()
            print('Perfil creado con exito.')
            
            mensaje_validacion = f'El perfil {nombre} se ha creado con exito.'
            
            return render_template('registrarse.html', mensaje_validacion=mensaje_validacion, tipos=tipos_perfiles)
        
        

    elif request.method == 'GET':
        """
            ACCESO POR GET
        Si se visita la vista desde el metodo GET, quiere decir
        que el usuario esta consultando la vista del formulario y
        no ha enviado nada.
        """
        return render_template('registrarse.html', tipos=tipos_perfiles)
    
    
    else:
        """
        Si la vista cae aca, es porque se esta accediendo mediante un
        metdo no permitido, es decir ni GET, ni POST, por lo tanto por
        seguridad no permitire el acceso
        """
        raise Error_Contexto('El metodo de acceso es invalido.')





#===>VISTAS DE LA GESTION DE EMPLEADOS
@app_perfiles_blueprint.route('/gestion_perfiles')
@manejo_errores
@permiso_superior
@login_required
def gestion_perfiles():
    """    
    Esta vista es donde se gestonaran los perfiles, mostrara los perfiles
    disponibles en un panel, donde el usuario Superior que es el unico que
    tiene acceso.
    """   
    
    perfil_buscado = request.args.get('perfil_buscado', type=str)
    pagina = request.args.get('pagina', 1, type=int)
    registros_por_pagina = 5

    #Aqui iniciamos la consulta a la base de datos en base al modelo
    #Especificado y esta se vera afectada por los filtros.
    query = Perfil.query
    if perfil_buscado:
        query = query.filter(Perfil.nombre_perfil.ilike(f"%{perfil_buscado}%"))
        
        
    #Aqui ordenamos apra que se filtren solo los perfiles acivos y se ordene
    # por orden alfabetico los nombres de los empelados
    query = query.filter(Perfil.usuario_activo == True).order_by(Perfil.id_perfil.desc())  
    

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
    return render_template('gestion_perfiles.html', perfiles=paginado.items, paginacion=paginado, filtros=filtros)


#Esta vista es para desactivar los perfiles
@app_perfiles_blueprint.route('/desactivar_perfil/<int:id_perfil>', methods=['POST'])
@manejo_errores
@login_required
@permiso_superior
def desactivar_perfil(id_perfil):
    """
    Simplemente al recibir la solicitud por POST,
    cambiara el estado del perfil que tenga ese
    id a desactivado
    """
    #Aqui buscamos el perfil que coincida con ese id
    perfil = Perfil.query.filter_by(id_perfil=id_perfil).first()
    
    #Y si lo encontramos, cambiamos su estado y lo guardamos
    if perfil:
        perfil.usuario_activo = False
        db.session.commit()  
    else:
        raise Error_Contexto('El perfil no fue encontrado para desactivar.')
        
    return redirect(url_for('app_perfiles.gestion_perfiles'))



@app_perfiles_blueprint.route('/perfiles_desactivados')
@manejo_errores
@permiso_superior
@login_required
def perfiles_desactivados():
    """    
    Esta vista es donde se gestonaran los perfiles desactivados, mostrara los perfiles disponibles en un panel, donde el usuario Superior que es el unico que tiene acceso.
    """   
    
    perfil_buscado = request.args.get('perfil_buscado', type=str)
    pagina = request.args.get('pagina', 1, type=int)
    registros_por_pagina = 5

    #Aqui iniciamos la consulta a la base de datos en base al modelo
    #Especificado y esta se vera afectada por los filtros.
    query = Perfil.query
    if perfil_buscado:
        query = query.filter(Perfil.nombre_perfil.ilike(f"%{perfil_buscado}%"))
        
        
    #Aqui ordenamos apra que se filtren solo los perfiles acivos y se ordene
    # por orden alfabetico los nombres de los empelados
    query = query.filter(Perfil.usuario_activo == False).order_by(Perfil.id_perfil.desc())  
    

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
    return render_template('perfiles_desactivados.html', perfiles=paginado.items, paginacion=paginado, filtros=filtros)



#Esta vista es para activar los perfiles
@app_perfiles_blueprint.route('/activar_perfil/<int:id_perfil>', methods=['POST'])
@manejo_errores
@login_required
@permiso_superior
def activar_perfil(id_perfil):
    """
    Simplemente al recibir la solicitud por POST,
    cambiara el estado del perfil que tenga ese
    id a activado
    """
    #Aqui buscamos el perfil que coincida con ese id
    perfil = Perfil.query.filter_by(id_perfil=id_perfil).first()
    
    #Y si lo encontramos, cambiamos su estado y lo guardamos
    if perfil:
        perfil.usuario_activo = True
        db.session.commit()  
    else:
        raise Error_Contexto('El perfil no fue encontrado para activar.')
        
    return redirect(url_for('app_perfiles.perfiles_desactivados'))




#Cone sta vista borraremos a los perfiles
@app_perfiles_blueprint.route('/borrar_perfil/<int:id_perfil>', methods=['POST'])
@manejo_errores
@login_required
@permiso_superior
def borrar_perfil(id_perfil):
    #Borrara el empelado que coincida con la cedula recibida
    #De lo contrario arrojara recurso no encontrado
    perfil = Perfil.query.get_or_404(id_perfil)
    db.session.delete(perfil)
    db.session.commit()
        
    return redirect(url_for('app_perfiles.perfiles_desactivados'))





@app_perfiles_blueprint.route('/cambiar_contrasena/<int:id_perfil>/', methods=['GET', 'POST'])
@login_required
def cambiar_contrasena(id_perfil):
    perfil = Perfil.query.get_or_404(id_perfil)

    if request.method == 'POST':
        nueva_contrasena = request.form.get('contrasena')
        #Actualizamos la contrasena
        perfil.establecer_contraseña(nueva_contrasena)
        db.session.commit()

        return redirect(url_for('app_perfiles.gestion_perfiles'))

    return render_template('cambiar_contrasena.html', perfil=perfil)    

