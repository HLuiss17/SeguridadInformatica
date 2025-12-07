from flask import (
    Flask, render_template, request, redirect, session,
    url_for, make_response
)
from config.db import init_db, mysql
from models.usuario import Usuario
from models.datos import Datos
from models.auditoria import Auditoria
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import padding
from math import ceil
import base64

app = Flask(__name__)
app.secret_key = "supersecreto"

# Inicializar DB
init_db(app)


# ========================
# LOGIN
# ========================
@app.route("/", methods=["GET", "POST"])
def login():
    mensaje = None

    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        usuario = Usuario.obtener_por_email(email)
        if usuario:
            usuario_id, usuario_nombre, _, hashed_password, _ = usuario
            if Usuario.verificar_password(hashed_password, password):
                session["usuario_id"] = usuario_id
                session["usuario_nombre"] = usuario_nombre
                Auditoria.registrar(usuario_id, "Login exitoso")
                return redirect(url_for("dashboard"))
            else:
                mensaje = "Contraseña incorrecta."
        else:
            mensaje = "El email no existe."

    return render_template("login.html", mensaje=mensaje)


# ========================
# REGISTRO con descarga de clave privada
# ========================
@app.route("/registro", methods=["GET", "POST"])
def registro():
    mensaje = None

    if request.method == "POST":
        nombre = request.form["nombre"]
        email = request.form["email"]
        password = request.form["password"]

        try:
            # Crear usuario
            usuario_id, private_key_pem = Usuario.crear(nombre, email, password)

            Auditoria.registrar(usuario_id, "Registro de nuevo usuario")

            # DESCARGA DE CLAVE PRIVADA
            response = make_response(private_key_pem)
            response.headers["Content-Disposition"] = "attachment; filename=clave_privada.pem"
            response.mimetype = "application/x-pem-file"
            return response

        except Exception as e:
            print("Error:", e)
            mensaje = "El email ya está registrado."

    return render_template("registro.html", mensaje=mensaje)


# ========================
# DASHBOARD
# ========================
@app.route("/dashboard")
def dashboard():
    if "usuario_id" not in session:
        return redirect(url_for("login"))
    return render_template("index.html", usuario=session["usuario_nombre"])


# ========================
# LOGOUT
# ========================
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ========================
# CIFRAR TEXTO
# ========================
@app.route("/cifrar", methods=["GET", "POST"])
def cifrar():
    if "usuario_id" not in session:
        return redirect(url_for("login"))

    resultado = None

    if request.method == "POST":
        texto = request.form["texto"]
        usuario_id = session["usuario_id"]

        public_pem = Usuario.obtener_clave_publica(usuario_id)
        public_key = serialization.load_pem_public_key(public_pem.encode())

        cifrado = public_key.encrypt(
            texto.encode(),
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None,
            ),
        )

        cifrado_b64 = base64.b64encode(cifrado).decode()

        # Guardar
        Datos.guardar(usuario_id, cifrado_b64)
        Auditoria.registrar(usuario_id, "Cifrado de texto")

        resultado = cifrado_b64

    return render_template("cifrar.html", resultado=resultado, usuario=session["usuario_nombre"])


# ========================
# DESCIFRAR
# ========================
@app.route("/descifrar", methods=["GET", "POST"])
def descifrar():
    if "usuario_id" not in session:
        return redirect(url_for("login"))

    usuario_id = session["usuario_id"]
    resultado = None

    if request.method == "POST":
        archivo = request.files.get("clave_privada")
        texto_cifrado = request.form.get("cifrado")

        if not archivo:
            resultado = "Debes subir tu archivo de clave privada."
            return render_template("descifrar.html", resultado=resultado)

        try:
            private_key = serialization.load_pem_private_key(
                archivo.read(),
                password=None
            )

            cifrado_bytes = base64.b64decode(texto_cifrado)

            resultado = private_key.decrypt(
                cifrado_bytes,
                padding.OAEP(
                    mgf=padding.MGF1(algorithm=hashes.SHA256()),
                    algorithm=hashes.SHA256(),
                    label=None,
                ),
            ).decode()

            Auditoria.registrar(usuario_id, "Descifrado de texto")

        except Exception as e:
            resultado = f"Error al descifrar: {e}"

    return render_template("descifrar.html", resultado=resultado, usuario=session["usuario_nombre"])


# ========================
# PAGINACIÓN DE DATOS
# ========================
@app.route("/datos")
def datos():
    if "usuario_id" not in session:
        return redirect(url_for("login"))

    usuario_id = session["usuario_id"]
    todos = Datos.obtener(usuario_id)

    page = request.args.get("page", 1, type=int)
    per_page = 4
    total_pages = ceil(len(todos) / per_page)

    start = (page - 1) * per_page
    end = start + per_page
    datos_pagina = todos[start:end]

    return render_template("datos.html",
                           datos=datos_pagina,
                           usuario=session["usuario_nombre"],
                           page=page,
                           total_pages=total_pages)


# ========================
# RUN
# ========================
if __name__ == "__main__":
    app.run(debug=True)
