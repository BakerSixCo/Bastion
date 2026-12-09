# Measurements 2: not-covered entries, keyword meaning matching, rank fusion (tested on the PC; tuned on the Gemini dev set, so optimistic until a sealed test)

Columns: dev covered right page in first 5 (typed / spoken) | dev uncovered nothing listed (typed / spoken) | tuning lay exact, same-topic of 87 | tuning uncovered nothing listed of 27 | covered subject of 95. Final setting: guide_tags.FINAL = gated exact m -0.02 fuse 5 (float16 vectors give the same row).

## measure-decoys

```
  shipped hybrid (names only)        | 87/171 88/171 (= 175/342) | 51/60 30/60 | 85, 86 | 17 | 86
  gated low 0.63 high 0.72           | 156/171 150/171 (= 306/342) | 9/60 0/60 | 80, 86 | 11 | 86
  gated 0.63/0.72 decoy margin -0.04 | 153/171 153/171 (= 306/342) | 42/60 23/60 | 82, 86 | 15 | 85
  gated 0.63/0.72 decoy margin -0.02 | 145/171 147/171 (= 292/342) | 52/60 34/60 | 82, 85 | 18 | 84
  gated 0.63/0.72 decoy margin 0.0   | 126/171 125/171 (= 251/342) | 57/60 52/60 | 82, 84 | 20 | 82
  gated 0.63/0.72 decoy margin 0.02  | 106/171 96/171 (= 202/342) | 59/60 58/60 | 81, 83 | 21 | 71
  gated low 0.66 high 0.72           | 148/171 155/171 (= 303/342) | 20/60 4/60 | 84, 86 | 14 | 87
  gated 0.66/0.72 decoy margin -0.04 | 146/171 152/171 (= 298/342) | 43/60 24/60 | 84, 86 | 17 | 86
  gated 0.66/0.72 decoy margin -0.02 | 141/171 146/171 (= 287/342) | 53/60 35/60 | 83, 85 | 19 | 84
  gated 0.66/0.72 decoy margin 0.0   | 126/171 124/171 (= 250/342) | 57/60 53/60 | 83, 84 | 20 | 82
  gated 0.66/0.72 decoy margin 0.02  | 106/171 96/171 (= 202/342) | 59/60 58/60 | 81, 83 | 21 | 71
  gated low 0.69 high 0.72           | 135/171 145/171 (= 280/342) | 37/60 17/60 | 85, 86 | 20 | 86
  gated 0.69/0.72 decoy margin -0.04 | 135/171 143/171 (= 278/342) | 45/60 27/60 | 85, 86 | 21 | 85
  gated 0.69/0.72 decoy margin -0.02 | 130/171 139/171 (= 269/342) | 53/60 37/60 | 84, 85 | 23 | 84
  gated 0.69/0.72 decoy margin 0.0   | 120/171 118/171 (= 238/342) | 57/60 53/60 | 83, 84 | 23 | 82
  gated 0.69/0.72 decoy margin 0.02  | 104/171 94/171 (= 198/342) | 59/60 58/60 | 82, 83 | 24 | 71
```

## measure-sym

```
  shipped hybrid (names only)        | 87/171 88/171 (= 175/342) | 51/60 30/60 | 85, 86 | 17 | 86
  owner sym tau 0.8 count floor 1.0 margin None | 0/171 0/171 (= 0/342) | 60/60 60/60 | 1, 1 | 27 | 0
  owner sym tau 0.8 count floor 1.0 margin -0.02 | 0/171 0/171 (= 0/342) | 60/60 60/60 | 1, 1 | 27 | 0
  owner sym tau 0.8 count floor 2.0 margin None | 0/171 0/171 (= 0/342) | 60/60 60/60 | 0, 0 | 27 | 0
  owner sym tau 0.8 count floor 2.0 margin -0.02 | 0/171 0/171 (= 0/342) | 60/60 60/60 | 0, 0 | 27 | 0
  owner sym tau 0.8 idf floor 1.0 margin None | 0/171 0/171 (= 0/342) | 60/60 60/60 | 1, 1 | 27 | 0
  owner sym tau 0.8 idf floor 1.0 margin -0.02 | 0/171 0/171 (= 0/342) | 60/60 60/60 | 1, 1 | 27 | 0
  owner sym tau 0.8 idf floor 3.0 margin None | 0/171 0/171 (= 0/342) | 60/60 60/60 | 0, 0 | 27 | 0
  owner sym tau 0.8 idf floor 3.0 margin -0.02 | 0/171 0/171 (= 0/342) | 60/60 60/60 | 0, 0 | 27 | 0
  owner sym tau 0.84 count floor 1.0 margin None | 35/171 99/171 (= 134/342) | 38/60 4/60 | 31, 33 | 21 | 3
  owner sym tau 0.84 count floor 1.0 margin -0.02 | 32/171 98/171 (= 130/342) | 56/60 45/60 | 31, 33 | 22 | 2
  owner sym tau 0.84 count floor 2.0 margin None | 10/171 51/171 (= 61/342) | 54/60 26/60 | 14, 16 | 23 | 0
  owner sym tau 0.84 count floor 2.0 margin -0.02 | 8/171 41/171 (= 49/342) | 59/60 57/60 | 14, 16 | 26 | 0
  owner sym tau 0.84 idf floor 1.0 margin None | 34/171 76/171 (= 110/342) | 38/60 4/60 | 24, 32 | 21 | 3
  owner sym tau 0.84 idf floor 1.0 margin -0.02 | 32/171 97/171 (= 129/342) | 56/60 45/60 | 29, 33 | 22 | 2
  owner sym tau 0.84 idf floor 3.0 margin None | 11/171 49/171 (= 60/342) | 52/60 19/60 | 14, 17 | 23 | 0
  owner sym tau 0.84 idf floor 3.0 margin -0.02 | 9/171 45/171 (= 54/342) | 59/60 56/60 | 15, 17 | 26 | 0
  owner sym tau 0.88 count floor 1.0 margin None | 164/171 155/171 (= 319/342) | 0/60 0/60 | 70, 83 | 0 | 74
  owner sym tau 0.88 count floor 1.0 margin -0.02 | 150/171 147/171 (= 297/342) | 50/60 35/60 | 71, 83 | 15 | 74
  owner sym tau 0.88 count floor 2.0 margin None | 156/171 155/171 (= 311/342) | 2/60 0/60 | 59, 67 | 11 | 59
  owner sym tau 0.88 count floor 2.0 margin -0.02 | 139/171 144/171 (= 283/342) | 53/60 37/60 | 58, 66 | 20 | 56
  owner sym tau 0.88 idf floor 1.0 margin None | 163/171 152/171 (= 315/342) | 0/60 0/60 | 67, 78 | 0 | 66
  owner sym tau 0.88 idf floor 1.0 margin -0.02 | 150/171 147/171 (= 297/342) | 50/60 35/60 | 69, 81 | 15 | 72
  owner sym tau 0.88 idf floor 3.0 margin None | 159/171 152/171 (= 311/342) | 0/60 0/60 | 63, 74 | 6 | 56
  owner sym tau 0.88 idf floor 3.0 margin -0.02 | 140/171 145/171 (= 285/342) | 53/60 36/60 | 64, 71 | 20 | 55
  owner sym tau 0.92 count floor 1.0 margin None | 156/171 144/171 (= 300/342) | 5/60 0/60 | 48, 58 | 10 | 89
  owner sym tau 0.92 count floor 1.0 margin -0.02 | 137/171 132/171 (= 269/342) | 55/60 39/60 | 47, 56 | 22 | 86
  owner sym tau 0.92 count floor 2.0 margin None | 130/171 132/171 (= 262/342) | 25/60 9/60 | 33, 41 | 19 | 83
  owner sym tau 0.92 count floor 2.0 margin -0.02 | 121/171 116/171 (= 237/342) | 59/60 45/60 | 32, 39 | 23 | 81
  owner sym tau 0.92 idf floor 1.0 margin None | 154/171 139/171 (= 293/342) | 5/60 0/60 | 46, 57 | 10 | 89
  owner sym tau 0.92 idf floor 1.0 margin -0.02 | 137/171 131/171 (= 268/342) | 55/60 39/60 | 46, 56 | 22 | 86
  owner sym tau 0.92 idf floor 3.0 margin None | 143/171 138/171 (= 281/342) | 9/60 0/60 | 40, 55 | 12 | 86
  owner sym tau 0.92 idf floor 3.0 margin -0.02 | 130/171 124/171 (= 254/342) | 57/60 41/60 | 39, 52 | 22 | 83
  gated 0.63/0.72 decoy margin -0.02 | 145/171 147/171 (= 292/342) | 52/60 34/60 | 82, 85 | 18 | 84
```

## measure-mix

```
  gated meaning-keywords tau 0.86 margin -0.04 | 160/171 149/171 (= 309/342) | 38/60 20/60 | 68, 83 | 13 | 68
  gated meaning-keywords tau 0.86 margin -0.02 | 151/171 151/171 (= 302/342) | 49/60 34/60 | 71, 85 | 16 | 76
  gated meaning-keywords tau 0.88 margin -0.04 | 160/171 154/171 (= 314/342) | 38/60 20/60 | 75, 85 | 13 | 77
  gated meaning-keywords tau 0.88 margin -0.02 | 151/171 150/171 (= 301/342) | 50/60 34/60 | 75, 85 | 15 | 80
  gated meaning-keywords tau 0.9 margin -0.04 | 151/171 155/171 (= 306/342) | 41/60 22/60 | 79, 84 | 13 | 88
  gated meaning-keywords tau 0.9 margin -0.02 | 141/171 149/171 (= 290/342) | 51/60 34/60 | 80, 84 | 16 | 86
  gated meaning-keywords tau 0.92 margin -0.04 | 150/171 147/171 (= 297/342) | 44/60 26/60 | 79, 86 | 19 | 88
  gated meaning-keywords tau 0.92 margin -0.02 | 139/171 142/171 (= 281/342) | 53/60 37/60 | 79, 85 | 22 | 86
```

## measure-fuse

```
  gated exact m -0.04 fuse 1         | 153/171 157/171 (= 310/342) | 42/60 23/60 | 85, 87 | 15 | 88
  gated exact m -0.04 fuse 5         | 153/171 157/171 (= 310/342) | 42/60 23/60 | 85, 87 | 15 | 88
  gated exact m -0.04 fuse 60        | 153/171 156/171 (= 309/342) | 42/60 23/60 | 86, 87 | 15 | 88
  gated exact m -0.02 fuse None      | 145/171 147/171 (= 292/342) | 52/60 34/60 | 82, 85 | 18 | 84
  gated exact m -0.02 fuse 1         | 145/171 150/171 (= 295/342) | 52/60 34/60 | 85, 86 | 18 | 86
  gated exact m -0.02 fuse 5         | 145/171 150/171 (= 295/342) | 52/60 34/60 | 85, 86 | 18 | 86
  gated exact m -0.02 fuse 60        | 145/171 148/171 (= 293/342) | 52/60 34/60 | 85, 86 | 18 | 86
  gated meaning-kw 0.9 m -0.04 fuse None | 151/171 155/171 (= 306/342) | 41/60 22/60 | 79, 84 | 13 | 88
  gated meaning-kw 0.9 m -0.04 fuse 1 | 151/171 159/171 (= 310/342) | 41/60 22/60 | 85, 86 | 13 | 90
  gated meaning-kw 0.9 m -0.04 fuse 5 | 151/171 159/171 (= 310/342) | 41/60 22/60 | 84, 86 | 13 | 90
  gated meaning-kw 0.9 m -0.04 fuse 60 | 151/171 157/171 (= 308/342) | 41/60 22/60 | 83, 86 | 13 | 90
  gated meaning-kw 0.9 m -0.02 fuse None | 141/171 149/171 (= 290/342) | 51/60 34/60 | 80, 84 | 16 | 86
  gated meaning-kw 0.9 m -0.02 fuse 1 | 142/171 151/171 (= 293/342) | 51/60 34/60 | 84, 85 | 16 | 87
  gated meaning-kw 0.9 m -0.02 fuse 5 | 142/171 151/171 (= 293/342) | 51/60 34/60 | 83, 85 | 16 | 87
  gated meaning-kw 0.9 m -0.02 fuse 60 | 142/171 150/171 (= 292/342) | 51/60 34/60 | 83, 85 | 16 | 87
```
