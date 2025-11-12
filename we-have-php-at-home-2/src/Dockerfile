# powershell isn't yet on trixie (blame microsoft)
FROM httpd:bookworm

RUN apt-get update && \
    apt-get install -y wget && \
    wget -q https://packages.microsoft.com/config/debian/12/packages-microsoft-prod.deb && \
    dpkg -i packages-microsoft-prod.deb && \
    rm packages-microsoft-prod.deb && \
    apt-get update && \
    apt-get install -y powershell

RUN sed -i '/#LoadModule rewrite_module/s/^#//g' /usr/local/apache2/conf/httpd.conf
RUN sed -i '/#LoadModule cgid_module/s/#//g' /usr/local/apache2/conf/httpd.conf
RUN echo '<Directory /usr/local/apache2/htdocs>' >> /usr/local/apache2/conf/httpd.conf && \
    echo '    AllowOverride All' >> /usr/local/apache2/conf/httpd.conf && \
    echo '</Directory>' >> /usr/local/apache2/conf/httpd.conf

RUN mkdir /opt/psweb/
RUN mkdir /opt/psweb/users/
RUN chown www-data:www-data /opt/psweb/users/

RUN head -c 32 /dev/urandom | base64 > /opt/psweb/secret.key
RUN openssl passwd -6 $(cat /dev/urandom | tr -dc 'a-zA-Z0-9' | fold -w 16 | head -n 1) > /opt/psweb/users/admin
RUN openssl passwd -6 "guest" > /opt/psweb/users/guest

RUN rm -rf /usr/local/apache2/htdocs
COPY htdocs /usr/local/apache2/htdocs

COPY lib.ps1 /opt/psweb/
COPY templates /opt/psweb/templates
