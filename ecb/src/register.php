<?php

if (!isset($_POST["user"])) {
    echo "Please provide a username";
} elseif ($_POST["user"] === "admin") {
    echo "No hacking pls...";
} else {
    setcookie("session", bin2hex(openssl_encrypt(gzdeflate(serialize(["user" => $_POST["user"]])), "aes-128-ecb", getenv("AES_KEY"), OPENSSL_RAW_DATA)));
    echo "You are now registered!";
}

?>
