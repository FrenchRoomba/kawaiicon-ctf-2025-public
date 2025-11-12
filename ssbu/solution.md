- decompile to find that command input "Rising Tackle" (charge down + up a) has been added to mario
- upon doing this, a pop up will appear showing the flag
	- on emu this popup wont show up, but it will appear in the log (`cargo skyline listen`) and will also appear at `%AppData%\Ryujinx\sdcard\atmosphere\contents\01006A800016E000\manual_html\html-document\temp.htdocs\index.html`
    	- the write to this temp file also shows in ryujinx logs
    	```
		00:01:48.269 |S| HLE.OsThread.43 ServiceAm Start: Stubbed. DocumentKind: OfflineHtmlPage
		00:01:48.269 |S| HLE.OsThread.43 ServiceAm Start: Stubbed. ApplicationId: 0
		00:01:48.269 |S| HLE.OsThread.43 ServiceAm Start: Stubbed. DocumentPath: temp.htdocs/index.html
		```
- the flag is actually just the last 16 bytes of the file `data.arc:/fighter/mario/model/body/c00/model.nusktb`
- if the solver doesn't have a switch or emulator, they can also solve by downloading a copy of the game and extracting that file
- final flag is `kawaiicon{51BBF8BE3FCD383C02F1453F0000803F}`