from flask import render_template, request, flash
from models.usuario import Usuario
from models.datos import Datos
from cryptography.fernet import Fernet


class MainController:

    # Página principal
    @staticmethod
    def index():
        return render_template("index.html")

    # ------------------ CIFRAR ------------------
    @staticmethod
    def cifrar():
        if request.method == "POST":
            texto = request.form["texto"]
            usuario_id = 1  # usuario fijo por ahora

            # Traer clave del usuario
            clave = Usuario.obtener_clave(usuario_id)
            fernet = Fernet(clave.encode())

            # Cifrar
            cifrado = fernet.encrypt(texto.encode()).decode()

            # Guardar en la base
            Datos.guardar(usuario_id, cifrado)

            return render_template("cifrar.html", resultado=cifrado)

        return render_template("cifrar.html")

    # ------------------ DESCIFRAR ------------------
    @staticmethod
    def descifrar():
        if request.method == "POST":
            texto_cifrado = request.form["cifrado"]
            usuario_id = 1

            clave = Usuario.obtener_clave(usuario_id)
            fernet = Fernet(clave.encode())

            try:
                original = fernet.decrypt(texto_cifrado.encode()).decode()
                return render_template("descifrar.html", resultado=original)
            except:
                flash("El texto o la clave son incorrectos", "danger")

        return render_template("descifrar.html")

    # ------------------ VER DATOS ------------------
    @staticmethod
    def datos():
        usuario_id = 1
        registros = Datos.obtener(usuario_id)
        return render_template("datos.html", datos=registros)
