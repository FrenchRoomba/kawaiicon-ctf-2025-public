This challenges expects the solver to place a symbolic link in the zip file, using the unchecked `backstory.txt` file, and use the fact that the system extracts the zip to view another path.

Creator solve path:
- Create a symbolic link to the target path `ln -s /code/flag.txt backstory.txt`
- Copy the stats from one of the examples to `stats.json` to pass validation.
- Zip it while preserving links via `zip --symlinks solve.zip stats.json backstory.txt`
- Upload the `solve.zip` file to the site

If done correctly, the backstory in the returned page should include the text file targeted by `backstory.txt`
