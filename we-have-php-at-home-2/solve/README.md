A classic type confusion issue that is present in Powershell. Just imagine it is PHP.

```psh
$calculatedSignature = New-Signature -data $dataToSign -key $secretKey
if ($jsonData.signature -eq $calculatedSignature) {
```

What happens if we set signature to True? True compared to any string is True, passing the check.
