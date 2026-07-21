# SQL Injection Lab

Laboratorio local para demostrar la diferencia entre una consulta SQL construida por concatenación y una consulta parametrizada.

## Requisitos

- Docker Engine
- Docker Compose

## Iniciar manualmente

Desde esta carpeta:

```bash
docker compose up --build
```

Abrir `http://localhost:3100` en el navegador. Se usa este puerto para evitar colisiones con servidores de desarrollo y Service Workers que suelen ocupar `localhost:3000` o `localhost:5173`.

Los servicios no tienen política de reinicio automático (`restart: "no"`) y MySQL no está publicado en el host. Al reiniciar el equipo no se iniciará ningún servicio del laboratorio por sí solo.

## Detener

```bash
docker compose down
```

Para eliminar también los datos de MySQL y volver a ejecutar el script inicial:

```bash
docker compose down -v
```

## Contenido del laboratorio

- `/api/login/vulnerable`: concatena valores de forma intencionalmente insegura.
- `/api/login/secure`: usa `execute()` con parámetros separados.
- `db/init.sql`: crea usuarios ficticios para la demostración.
- Frontend Vue: carga ejemplos de forma automática y permite comparar ambas rutas.

La ruta vulnerable y la visualización de la consulta existen únicamente con fines educativos dentro de este entorno local. No usar este código como base para una aplicación real.
