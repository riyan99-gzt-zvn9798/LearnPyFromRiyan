---
title: Strings
summary: Quotes, escapes, slices, methods and formats for text.
related: 1.6, 1.7, 1.8, 1.9, syntax/values-and-operators
source: GE093 | Python documentation | Python Software Foundation | String methods | https://docs.python.org/3/library/stdtypes.html#string-methods
source: GE093 | Python documentation | Python Software Foundation | String and bytes literals | https://docs.python.org/3/reference/lexical_analysis.html#string-and-bytes-literals
source: GE093 | Python documentation | Python Software Foundation | Format specification mini-language | https://docs.python.org/3/library/string.html#format-specification-mini-language
---

## Write a string

| You write | What it is |
|---|---|
| `"text"` or `'text'` | an ordinary string |
| `"""text"""` | a string that can run over several lines |
| `f"Row {n}"` | an f-string: fills in the value of `n` |
| `r"C:\new"` | a raw string: backslashes stay backslashes |
| `b"text"` | bytes, not text |
| `t"Row {n}"` | a template string, new in 3.14, mainly for people who write libraries |

Escapes, inside ordinary strings and f-strings:

| You write | You get |
|---|---|
| `\n` | a new line |
| `\t` | a tab |
| `\\` | a backslash |
| `\"` and `\'` | a quote |
| `\u00e9` | the character with this Unicode number, here `é` |

See lesson [[1.6|1.6]].

## Join, repeat, measure, search

```values "Operators and functions"
"sun" + "set" :: 'sunset' :: joins
"ha" * 3 :: 'hahaha' :: repeats
len("sunset") :: 6 :: number of characters
"set" in "sunset" :: True :: appears in
"Ant" < "Bee" :: True :: comes before it, capitals first
ord("A") :: 65 :: the Unicode number of a character
chr(65) :: 'A' :: the character with that number
repr("tea") :: "'tea'" :: how you'd write it in code
```

## Index and slice

```values "Positions"
word = "painting"
---
word[0] :: 'p' :: the first
word[-1] :: 'g' :: the last
word[2:5] :: 'int' :: from 2 up to, but not including, 5
word[:5] :: 'paint' :: the first five
word[5:] :: 'ing' :: from 5 to the end
word[-3:] :: 'ing' :: the last three
word[::2] :: 'pitn' :: every second one
word[::-1] :: 'gnitniap' :: backwards
word[20] :: IndexError :: an index must exist
word[20:] :: '' :: a slice needn't
```

See lesson [[1.7|1.7]].

## Methods that give a new string

```values "Changing"
"  tea ".strip() :: 'tea' :: spaces off both ends
"  tea ".lstrip() :: 'tea ' :: off the left end
"  tea ".rstrip() :: '  tea' :: off the right end
"--tea-".strip("-") :: 'tea' :: these characters off both ends
"Tea".lower() :: 'tea' :: small letters
"Tea".upper() :: 'TEA' :: capitals
"green tea".title() :: 'Green Tea' :: a capital for every word
"green TEA".capitalize() :: 'Green tea' :: one capital at the start
"Straße".casefold() :: 'strasse' :: for comparing without capitals, in any language
"tea".replace("t", "s") :: 'sea' :: replaces every match
"a.txt".removesuffix(".txt") :: 'a' :: off the end, if it's there
"no-tea".removeprefix("no-") :: 'tea' :: off the start, if it's there
"7".zfill(3) :: '007' :: zeros in front
"tea".center(9, "*") :: '***tea***' :: in the middle of a width
"tea".ljust(6) + "|" :: 'tea   |' :: left, with spaces after it
"tea".rjust(6) :: '   tea' :: right, with spaces before it
```

## Methods that search or test

```values "Searching and testing"
"banana".count("an") :: 2 :: how many times
"banana".find("n") :: 2 :: first position, or -1
"banana".rfind("n") :: 4 :: last position, or -1
"banana".index("n") :: 2 :: like `find`, but an error if it isn't there
"banana".index("x") :: ValueError :: not found
"a.txt".startswith("a") :: True :: begins with
"a.txt".endswith((".txt", ".md")) :: True :: ends with one of these
"42".isdecimal() :: True :: only digits
"tea".isalpha() :: True :: only letters
"tea42".isalnum() :: True :: only letters and digits
"  ".isspace() :: True :: only spaces, tabs and new lines
"TEA".isupper() :: True :: only capitals
"tea".islower() :: True :: only small letters
```

## Split and join

```values "Splitting and joining"
"one  two".split() :: ['one', 'two'] :: at spaces, however many
"a,b,,c".split(",") :: ['a', 'b', '', 'c'] :: at every comma
"a,b,c".split(",", 1) :: ['a', 'b,c'] :: only the first
"a,b,c".rsplit(",", 1) :: ['a,b', 'c'] :: only the last
"x=1=2".partition("=") :: ('x', '=', '1=2') :: always three parts
"one\ntwo".splitlines() :: ['one', 'two'] :: at new lines
", ".join(["a", "b"]) :: 'a, b' :: a list of strings into one
```

See lesson [[1.8|1.8]].

## F-string formats

After the value comes a colon, and then these parts, in this order: fill and alignment, sign, width, thousands, decimals, type.

```values "Formats"
n = 1234.5
s = "tea"
---
f"{n:.2f}" :: '1234.50' :: two decimals
f"{n:,.0f}" :: '1,234' :: thousands, no decimals
f"{n:_.1f}" :: '1_234.5' :: underscores between thousands
f"{n:+.1f}" :: '+1234.5' :: always a sign
f"{n:.1e}" :: '1.2e+03' :: scientific notation
f"{0.256:.1%}" :: '25.6%' :: a percentage
f"{7:03}" :: '007' :: zeros in front
f"{255:x}" :: 'ff' :: hexadecimal
f"{5:b}" :: '101' :: binary
f"{s:<6}|" :: 'tea   |' :: left
f"{s:>6}|" :: '   tea|' :: right
f"{s:^7}|" :: '  tea  |' :: in the middle
f"{s:*^7}" :: '**tea**' :: with a fill character
f"{s:.2}" :: 'te' :: at most 2 characters
f"{s!r}" :: "'tea'" :: with quotes, as in code
f"{s=}" :: "s='tea'" :: the name as well
f"{{s}}" :: '{s}' :: real braces
```

See lesson [[1.9|1.9]].
