from flask_mysqldb import MySQL

# Instancia global de MySQL
mysql = MySQL()

def init_db(app):
    app.config["MYSQL_HOST"] = "localhost"
    app.config["MYSQL_USER"] = "root"
    app.config["MYSQL_PASSWORD"] = "12345"
    app.config["MYSQL_DB"] = "seguridad_app"
    
    # Inicializa MySQL con la app
    mysql.init_app(app)
    return mysql
