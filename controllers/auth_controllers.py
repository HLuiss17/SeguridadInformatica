from flask import render_template, request, redirect, session, flash
from models.usuario import Usuario
from models.auditoria import Auditoria


class AuthController:

    @staticmethod
    def login():
        if request.method == "POST":
            email = request.form["email"].strip().lower()
            password = request.form["password"]

            user = Usuario.obtener_por_email(email)

            if not user:
                flash("Usuario no encontrado", "danger")
                return render_template("login.html")

            user_id, nombre, email_db, hashed_pass, clave = user

            if not Usuario.verificar_password(hashed_pass, password):
                flash("Contraseña incorrecta", "danger")
                return render_template("login.html")

            session["usuario_id"] = user_id
            session["nombre"] = nombre

            Auditoria.registrar(user_id, "Inicio de sesión")

            return redirect("/dashboard")  # mejor redirigir a dashboard

        return render_template("login.html")

    @staticmethod
    def registro():
        if request.method == "POST":
            nombre = request.form["nombre"].strip()
            email = request.form["email"].strip().lower()
            password = request.form["password"]

            try:
                Usuario.crear(nombre, email, password)
                flash("Usuario registrado correctamente", "success")
                return redirect("/login")
            except Exception:
                flash("El email ya está registrado", "danger")
                return render_template("registro.html")

        return render_template("registro.html")

    @staticmethod
    def logout():
        Auditoria.registrar(session.get("usuario_id"), "Cierre de sesión")
        session.clear()
        return redirect("/login")
