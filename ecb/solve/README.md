By using ECB, we're able to have the server "encrypt" a perfectly valid session cookie smuggled inside of the session the server gives us, strip out the extra bits, and be left with a block that decrypts to our admin session.
[Block cipher modes of operation](https://en.wikipedia.org/wiki/Block_cipher_mode_of_operation#Electronic_codebook_%28ECB%29)
