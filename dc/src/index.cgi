#!/bin/bash

printf "Content-Type: text/html\r\n"
printf "\r\n"

echo "<h1>welcome to my web page!</h1>"
echo "<h3><marquee><blink>now rfc8032 compatible*!<p><font size='1' color='lightgrey'>*except for the backdoor in <tt>verify.dc</tt></font></p></blink></marquee></h3>"

function die() {
    echo "<p><font color=red>$1</font></p>"
    exit
}

test -n "${HTTP_TOKEN-}" || die "You are not logged in! Try sending the header <tt>Token: guest:2334625fb8ee80e1a682974e013b94c52facceb1381fd9a14cd9aef9dd2700a185e240ec87864288377f4e3fbd2a56de20c324d54d68ea5fab19651dd45f210f</tt>"

IFS=: read -r user sig <<<"$HTTP_TOKEN"
[[ "$sig" =~ ^[0-9a-f]{128}$ ]] || die "Invaild signature format!"

pubkey="d0b78b1d2693564b142e236f2cfc6273be557b9443d1d5bd04d5d714ba70408b"

sha512="$(cat <(echo -n "$sig" | head -c 64 | xxd -p -r) <(echo -n "$pubkey" | xxd -p -r) <(echo -n "$user") | sha512sum | awk '{print $1}')"
# dc stands for "do cryptography"
result="$(printf "%s\n%s\n%s\n" "$sig" "$sha512" "$pubkey" | tr a-f A-F | dc -f verify.dc)"
[[ "1" == "$result" ]] || die "Signature verification failed!"

echo "<p>You are authenticated as <b>$user</b>!</p>"
[[ "admin" == "$user" ]] || die "You do not have flag access :("

echo "<p>The flag is <tt>$(cat /flag.txt)</tt></p>"

