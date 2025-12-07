from config.db import mysql
from werkzeug.security import generate_password_hash, check_password_hash
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization
import re


class Usuario:

    @staticmethod
    def validar_password(password):
        """Valida que la contraseña cumpla con un formato seguro."""
        if len(password) < 8:
            return False, "La contraseña debe tener al menos 8 caracteres."
        if not re.search(r"[A-Z]", password):
            return False, "La contraseña debe contener al menos una letra mayúscula."
        if not re.search(r"[a-z]", password):
            return False, "La contraseña debe contener al menos una letra minúscula."
        if not re.search(r"\d", password):
            return False, "La contraseña debe contener al menos un número."
        if not re.search(r"[!@#$%^&*()_+\-=\[\]{}|;:,.<>?]", password):
            return False, "La contraseña debe contener al menos un carácter especial."
        return True, "Contraseña válida."

    @staticmethod
    def crear(nombre, email, password):
        cur = mysql.connection.cursor()
        hashed = generate_password_hash(password)

        # Generar par de claves RSA
        private_key = rsa.generate_private_key(
            public_exponent=65537, key_size=2048
        )
        public_key = private_key.public_key()

        # Serializar claves
        private_pem = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption(),
        ).decode()

        public_pem = public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        ).decode()

        # Guardar solo la pública en la base de datos
        cur.execute(
            "INSERT INTO usuarios (nombre, email, password, clave_publica) VALUES (%s, %s, %s, %s)",
            (nombre, email, hashed, public_pem),
        )
        mysql.connection.commit()

        # Obtener ID del usuario creado
        usuario_id = cur.lastrowid
        cur.close()

        # Retornar ID y clave privada
        return usuario_id, private_pem

    @staticmethod
    def obtener_por_email(email):
        cur = mysql.connection.cursor()
        cur.execute(
            "SELECT id, nombre, email, password, clave_publica FROM usuarios WHERE email=%s",
            (email,),
        )
        usuario = cur.fetchone()
        cur.close()
        return usuario

    @staticmethod
    def verificar_password(hashed_password, password):
        return check_password_hash(hashed_password, password)

    @staticmethod
    def obtener_clave_publica(usuario_id):
        """Obtener la clave pública de un usuario"""
        cur = mysql.connection.cursor()
        cur.execute(
            "SELECT clave_publica FROM usuarios WHERE id=%s", (usuario_id,)
        )
        clave = cur.fetchone()
        cur.close()
        if clave:
            return clave[0]
        return None
