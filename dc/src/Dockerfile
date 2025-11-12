FROM httpd:2.4.65-trixie
RUN apt-get -y update && apt-get -y install dc xxd && rm -rf /var/lib/apt/lists/*
COPY index.cgi /usr/local/apache2/cgi-bin/index.cgi
COPY verify.dc /usr/local/apache2/cgi-bin/verify.dc
RUN chmod +x /usr/local/apache2/cgi-bin/index.cgi
RUN sed -i.bak -e 's!ScriptAlias /cgi-bin/!ScriptAlias /!' /usr/local/apache2/conf/httpd.conf
RUN sed -i.bak -e 's!DirectoryIndex index.html!DirectoryIndex index.cgi!' /usr/local/apache2/conf/httpd.conf
CMD httpd-foreground -c "LoadModule cgi_module modules/mod_cgi.so"
