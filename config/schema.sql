-- =====================================
--  Crear la base de datos
-- =====================================
CREATE DATABASE IF NOT EXISTS seguridad_app;
USE seguridad_app;

-- =====================================
-- 2 Crear tabla de usuarios
-- =====================================
CREATE TABLE IF NOT EXISTS usuarios (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(50),
    email VARCHAR(100) UNIQUE,
    password VARCHAR(255) NOT NULL,
    clave_publica TEXT,  -- Clave pública RSA del usuario
    fecha_registro DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- =====================================
-- Insertar un usuario de ejemplo (clave pública de ejemplo)
-- =====================================
INSERT INTO usuarios (nombre, email, password, clave_publica) 
VALUES ("Luis", "luis@example.com", "123456",
        "-----BEGIN PUBLIC KEY-----\nMIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEA4Q0ziYAOZy/KeFjssv5g\nlkyCbOhdyfiilDyAtgYxZ08JrlXGvQFM6h0AHCfLNymYFC5ur+NTdHafP8t0sf1r\npML8wkTdaUpvq7dJLNVclPDo+mXs76gagvy53+YB0lAVgtQLP/jxPd3SZD84om9w\nRGqcL87nyNlh2RZJ6SICPPlOHrL4UVFmTucgOtvNDT9bmpa+POjUJEgXZ/qqgIdi\nrXx7t9Tx/JFiKMQxY4WsI5tpkUptw0LB6oGKozOeRQPj+hYm25Gnkh21Dsi2BuaK\nMTvUyZIUnbxuRqDhZJAoFxG1Kdr4/VYfYvYKMQsmlIMukKz1ZG2ZPPLN3leLWWf0\nNQIDAQAB\n-----END PUBLIC KEY-----");

-- =====================================
-- 3 Crear tabla de datos cifrados
-- =====================================
CREATE TABLE IF NOT EXISTS datos_cifrados (
    id INT AUTO_INCREMENT PRIMARY KEY,
    usuario_id INT,
    dato_cifrado TEXT,
    fecha DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
);

-- =====================================
-- 4 Crear tabla de auditoría
-- =====================================
CREATE TABLE IF NOT EXISTS auditoria (
    id INT AUTO_INCREMENT PRIMARY KEY,
    usuario_id INT,
    accion VARCHAR(100),
    ip VARCHAR(50),
    fecha DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(usuario_id) REFERENCES usuarios(id)
);

-- =====================================
-- 5️⃣ Consultas de prueba
-- =====================================
-- Ver todos los usuarios
SELECT * FROM usuarios;

-- Ver todos los datos cifrados
SELECT * FROM datos_cifrados;
