USE sql_lab;

CREATE TABLE IF NOT EXISTS usuarios (
  id INT UNSIGNED NOT NULL AUTO_INCREMENT,
  usuario VARCHAR(80) NOT NULL,
  password_demo VARCHAR(120) NOT NULL,
  rol VARCHAR(40) NOT NULL DEFAULT 'estudiante',
  PRIMARY KEY (id),
  UNIQUE KEY uq_usuario (usuario)
);

INSERT INTO usuarios (usuario, password_demo, rol) VALUES
  ('admin', 'admin123', 'administrador'),
  ('ana', 'secreto', 'estudiante'),
  ('O''Connor', 'segura', 'invitado');
