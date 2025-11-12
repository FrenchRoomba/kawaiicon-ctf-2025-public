FROM ghcr.io/frenchroomba/docker-vendor/nsjail:ubuntu-24.04

COPY linkedin_zip /home/ctf/chal/
RUN ln -s /flag.txt /home/ctf/chal/flag.txt

ENV EXEC_BIN=/chal/linkedin_zip
ENV JAIL_CWD=/chal
