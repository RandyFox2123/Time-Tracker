"""
    LANZADOR DEL PROYECTO
Este archivo python es el que se va a encargar de ejecutar el proyecto, tendra 
contiene configuaciones importantes como el modo desarrollo, puerto, etc.

Lo que hacemos es para que funcione es lo siguiente:

1-Traernos el __init__.py de la app principal y importar la funcion
inicializador_apps ya que es esta la que retorna la aplicacion
principal y la aplicacion de perfiles ya listos para operar,
luego guardamos en una variable llamada app_lanzador, una
instancia de este incializador.

#2 Esta funcion nos serve solo para levantar el servidor si este
archivo.py llamado lanzador.py se ejecuta directamente y no si
es importado y ejecutado desde otro archivo python para evitar
errores, al cumplirse la condicion, la instancia del app_lanzador
que retornar las apps, empieza a correr con el metodo run() el cual
tiene algunas configuraciones, como el puerto que va a usar, el modo
de desarrollo, etc.
"""

#1===>Importaciones nesesarias
from aplicaciones.principal import inicializador_apps
app_lanzador = inicializador_apps()

#2===>Levantador del servidor
if __name__ == '__main__':        
    app_lanzador.run(debug=True, port=5000)

        