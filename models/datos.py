from config.db import mysql

class Datos:

    @staticmethod
    def guardar(usuario_id, dato_cifrado):
        cur = mysql.connection.cursor()
        cur.execute(
            "INSERT INTO datos_cifrados (usuario_id, dato_cifrado) VALUES (%s, %s)",
            (usuario_id, dato_cifrado),
        )
        mysql.connection.commit()
        cur.close()

    @staticmethod
    def obtener(usuario_id):
        cur = mysql.connection.cursor()
        cur.execute(
            "SELECT dato_cifrado, fecha FROM datos_cifrados WHERE usuario_id=%s ORDER BY fecha DESC",
            (usuario_id,),
        )
        data = cur.fetchall()
        cur.close()
        return data
