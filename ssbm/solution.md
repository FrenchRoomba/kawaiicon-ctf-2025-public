- this replay crashes instantly when trying to play it, and cant be parsed by most parsers
- notice an early game end event on the first frame of the replay, removing it allows the replay to play normally, and one character is master hand
- reading the inputs from the game from the master hand port reveals the following:

```
Frame -123:
0x0        
Frame -122:
0x0        
Frame -121:
0x0        
Frame -120:
0x1200     
Frame -119:
0x202      
Frame -118:
0x1400     
Frame -117:
0x202      
Frame -116:
0x600      
Frame -115:
0x600      
Frame -114:
0x208
Frame -113:
0x408
Frame -112:
0x404
Frame -111:
0x808
Frame -110:
0x204
Frame -109:
0x202
Frame -108:
0x404
Frame -107:
0x1100
Frame -106:
0x1400
Frame -105:
0x408
Frame -104:
0x204
Frame -103:
0x204
Frame -102:
0x401
Frame -101:
0x600
Waiting for the debugger to disconnect...

K:\slippijstest>node test.js
Debugger listening on ws://127.0.0.1:60528/378c2eb3-97ee-40ff-a510-42ea70925d0b
For help, see: https://nodejs.org/en/docs/inspector
Debugger attached.
Frame -123:
0x0
Frame -122:
0x0
Frame -121:
0x0
Frame -120:
0x1200
Frame -119:
0x202
Frame -118:
0x1400
Frame -117:
0x202
Frame -116:
0x600
Frame -115:
0x600
Frame -114:
0x208
Frame -113:
0x408
Frame -112:
0x404
Frame -111:
0x808
Frame -110:
0x204
Frame -109:
0x202
Frame -108:
0x404
Frame -107:
0x1100
Frame -106:
0x1400
Frame -105:
0x408
Frame -104:
0x204
Frame -103:
0x204
Frame -102:
0x401
Frame -101:
0x600
Frame -100:
0x404
Frame -99:
0x300
Frame -98:
0x820
Frame -97:
0x0
<rest is 0>
```

- using this mapping
0 -> D-pad left
1 -> D-pad right
2 -> D-pad down
3 -> D-pad up
4 -> Z
5 -> R trigger (digital)
6 -> L trigger (digital)
7 -> A
8 -> B
9 -> X
10-> Y
11-> Start

(comes from the physical buttons bit set in the [spec](https://github.com/project-slippi/slippi-wiki/blob/master/SPEC.md#physical-buttons), but excluding unused bits)

- work out that on each frame 2 buttons are pressed
- turning those two buttons inputs into a base 12 number allows it to be converted into an ascii letter
  - example: 0x240
    - 0x240 = B + L-trigger
    - digits for B + L-trigger = (8, 6)
    - 8 is high digit, 6 is low digit
    - 8*12 + 6 = 102 = ascii f
- flag is `kawaiicon{ban_wobbling}`

might potentially be too hard, an easier version might be just putting the ascii hex codes straight into the buttons hex, but that raises the possibility of cheesing by just grepping through the file