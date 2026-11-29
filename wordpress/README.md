# Notas de Sebastian en WordPress

`content.json` define la portada y el archivo de entradas. Las entradas se escriben y publican desde WordPress.

## Vista previa local

1. Copiar `.env.example` a `.env`; elegir contraseñas distintas y completar los enlaces públicos. No subir `.env`.
2. Ejecutar `docker compose up -d db wordpress`.
3. Cuando la base y WordPress estén listos, ejecutar `docker compose run --rm cli sh /setup/setup.sh`.
4. Abrir <http://localhost:8085> y <http://localhost:8085/wp-admin/>. Las credenciales están en `.env`.

El sitio local está limitado a loopback y excluido de buscadores. El script crea las páginas que faltan y configura la navegación, la cabecera y el pie del tema.

El menú y el pie enlazan a `/projects.html#blog` en `PORTFOLIO_URL`. El sitio personal enlaza al blog desde la dirección `blog_url` configurada en site.json.

## InfinityFree

Crear una cuenta gratuita y un subdominio con HTTPS en su panel; instalar WordPress mediante Softaculous. Usar la dirección sin `www`. No usar su plan de pago ni comprar dominio.

Activar el tema gratuito Twenty Twenty-Five. Instalar Yoast SEO y WordPress Importer desde el directorio oficial. Importar `backups/contenido.xml` en Herramientas → Importar → WordPress y asignar las entradas a tu usuario. Configurar **Notas de Sebastian** como portada y **Blog** como página de entradas. Usar enlaces permanentes por nombre.

Los textos de la exportación contienen los enlaces configurados en `.env`: sustituir cualquier enlace local antes de publicar. Yoast conserva sus metadescripciones como metadatos importados; completar su asistente como sitio personal, sin activar servicios de pago. Revisar manualmente títulos y descripciones, sitemap y opciones de indexación.

Para una migración completa, usar la copia SQL y `wp-content.tar.gz` sobre una instalación nueva de WordPress con el mismo prefijo de tablas `wp_`. Importar la base mediante phpMyAdmin y subir el contenido por FTP. Cambiar `siteurl` y `home` en `wp_options` a la URL HTTPS pública y sustituir los enlaces locales en las entradas. La copia SQL contiene el usuario local. Cambiar sus credenciales en la instalación pública antes de usarla. Para conservar el usuario creado en el alojamiento, usar la importación WXR. Guardar SQL, copias, `.env`, `seed.php` y scripts fuera del directorio público.

## Copias y restauración

Desde esta carpeta, después de configurar el sitio:

```sh
mkdir -p backups
docker compose exec -T db sh -c 'mariadb-dump -uwordpress -p"$MARIADB_PASSWORD" wordpress' > backups/database.sql
docker compose exec -T wordpress tar -czf - -C /var/www/html wp-content > backups/wp-content.tar.gz
docker compose run --rm -T cli wp export --stdout > backups/contenido.xml
```

Preferir la copia SQL + contenido para restauración completa; el XML sirve para importar entradas y páginas. Ninguna copia se escribe en el directorio público.

Restaurar solo en una base vacía de una instalación de prueba: importar `database.sql`, extraer `wp-content.tar.gz` al volumen de WordPress y ejecutar `wp search-replace URL_ANTERIOR URL_NUEVA --all-tables-with-prefix --skip-columns=guid`. Comprobar inicio, entrada, imagen y acceso al panel antes de usarlo como procedimiento probado. En InfinityFree descargar archivos por FTP y exportar SQL mediante phpMyAdmin; guardar ambas copias fuera de `htdocs`.

## Rutina semanal

- Exportar SQL y archivos antes de actualizar.
- Actualizar WordPress, plugins y tema. Revisar después la portada, el archivo de entradas y la navegación.
- Comprobar enlaces de demos y errores de rastreo.
- Registrar fecha, mejora, comprobación y siguiente acción. Preparar o revisar una entrada.

La disponibilidad de 1–5 horas semanales debe confirmarla Sebastian personalmente.
