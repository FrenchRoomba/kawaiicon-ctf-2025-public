While it might be possible to solve it in zero seconds locally, remotely there's no way to do it that fast. So we need to cheat.

There's no bounds checks on negative numbers, so we can immediately jump negatively on the stack (by between 17-20 bytes) and partially overwrite the start time. Then, we can solve it normally.

This is a solution for the first game:

```
-2 -3
0 0
0 1
0 2
0 3
0 4
0 5
1 5
1 4
1 3
1 2
1 1
1 0
2 0
2 1
2 2
2 3
2 4
2 5
3 5
3 4
3 3
3 2
3 1
3 0
4 0
4 1
4 2
4 3
4 4
4 5
5 5
5 4
5 3
5 2
5 1
5 0
```