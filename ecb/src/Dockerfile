FROM php:8.4.12-apache-trixie
RUN mv "$PHP_INI_DIR/php.ini-production" "$PHP_INI_DIR/php.ini"
COPY flag.php register.php index.html /var/www/html/
