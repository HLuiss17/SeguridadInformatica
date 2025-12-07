from config.db import mysql
from flask import request

class Auditoria:

    @staticmethod
    def registrar(usuario_id, accion):
        cur = mysql.connection.cursor()
        ip = request.remote_addr or "127.0.0.1"

        cur.execute(
            """
            INSERT INTO auditoria(usuario_id, accion, ip)
            VALUES (%s, %s, %s)
            """,
            (usuario_id, accion, ip),
        )
        mysql.connection.commit()
        cur.close()
