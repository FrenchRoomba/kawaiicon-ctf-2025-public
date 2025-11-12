#!/usr/bin/pwsh

Import-Module /opt/psweb/lib.ps1

Set-RequestVariables

Write-Response -body (Read-Template "index")
