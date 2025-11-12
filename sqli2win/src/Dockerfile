FROM ghcr.io/frenchroomba/docker-vendor/nsjail:ubuntu-24.04
WORKDIR /home/ctf/chal

ENV JAIL_CWD=/chal
ENV EXEC_BIN=/chal/sqli2win
ENV TMP_ENABLED=1

RUN rm /home/ctf/chal/*

COPY nix /home/ctf/nix
COPY sqli2win .
COPY /flag.txt .

EXPOSE 1337/tcp

RUN chmod +x sqli2win
