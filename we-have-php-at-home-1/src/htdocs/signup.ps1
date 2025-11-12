#!/usr/bin/pwsh

Import-Module /opt/psweb/lib.ps1

Set-RequestVariables

if ($null -eq $global:FORM) {
    Write-Response -body (Read-Template "signup")
    Exit
}

if ($null -eq $global:FORM["username"] -or "" -eq $global:FORM["username"] -or $null -eq $global:FORM["password"] -or "" -eq $global:FORM["password"]) {
    Write-Response -status "400 Bad Request" -content_type "text/plain" -body "Missing username and/or password parameters"
    Exit
}

$username = $global:FORM["username"]
$password = $global:FORM["password"]

if (Test-BadChars $username) {
    Write-Response -status "400 Bad Request" -content_type "text/plain" -body "Username contains illegal characters"
    Exit
}

if ($username.ToLower().Equals('admin') -or (Test-UserExists $username)) {
    Write-Response -status "409 Conflict" -content_type "text/plain" -body "User already exists"
    Exit
}

Write-User $username $password

Write-Response -status "302 Found" -location "/login"
