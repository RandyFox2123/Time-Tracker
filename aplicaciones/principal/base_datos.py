

"""
    INSTANCIA DE SQLAlchemy
Es mediante esta istancia que vamos a poder gestionar las operaciones de la 
base de datos en el proyecto, ya que el ORM que usa flask, por cada cosa que
tenga que ver con la base de datos se manipulara con esta isntancia del ORM
es decir la variable db.

Por ejemplo al definir los modelos nesesitaremos importar e integrar este
db.    
"""

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
