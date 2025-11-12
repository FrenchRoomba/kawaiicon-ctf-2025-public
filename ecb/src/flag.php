<?php

// No oracles here
error_reporting(0);

if (!isset($_COOKIE["session"])) {
    echo "Please register to access this page";
} else {
    $session = unserialize(gzinflate(openssl_decrypt(hex2bin($_COOKIE["session"]), "aes-128-ecb", getenv("AES_KEY"), OPENSSL_RAW_DATA)));

    if ($session["user"] === "admin") {
        echo "Hello, admin! The flag is ".getenv("FLAG");
    } else {
        echo "Sorry " . $session["user"] . ": you do not have permission to view the flag";
    }
}

?>
