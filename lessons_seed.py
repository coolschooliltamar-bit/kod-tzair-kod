"""השיעורים שנטענים בהפעלה הראשונה. מורים יכולים לערוך ולהוסיף מתוך האתר."""

SEED_LESSONS = [
    {
        "title": "שלום עולם!", "emoji": "👋", "xp": 30,
        "content": """
ברוכים הבאים לפייתון! 🐍 פייתון היא שפה שבה אנחנו נותנים למחשב **הוראות**.

ההוראה הראשונה שלנו היא `print` – היא מדפיסה משהו על המסך.
את הטקסט שמים בתוך סוגריים ובתוך מירכאות:

```
print("שלום עולם!")
```

שימו לב: המחשב מאוד מדויק! אם שוכחים מירכאה או סוגר – תהיה שגיאה. זה בסדר, ככה לומדים 😉
""",
        "example": 'print("שלום עולם!")\nprint("אני מתכנת/ת!")',
        "challenge": "כתבו תוכנית שמדפיסה בדיוק את השורה: **Hello Python**",
        "starter": "# כתבו כאן את הקוד שלכם\n",
        "expected": "Hello Python",
        "hint": 'צריך print, סוגריים ומירכאות: print("...")',
    },
    {
        "title": "משתנים – קופסאות זיכרון", "emoji": "📦", "xp": 40,
        "content": """
**משתנה** הוא כמו קופסה עם שם, שבתוכה שומרים ערך.

```
name = "דנה"
age = 10
print(name)
print(age)
```

הסימן `=` אומר "שים בתוך הקופסה". אפשר לשנות את מה שבקופסה בכל רגע.
""",
        "example": 'animal = "חתול"\nlegs = 4\nprint(animal)\nprint(legs)',
        "challenge": "צרו משתנה בשם `score` עם הערך 100 והדפיסו אותו.",
        "starter": "score = \nprint(score)\n",
        "expected": "100",
        "hint": "score = 100",
    },
    {
        "title": "המחשב כמחשבון", "emoji": "🧮", "xp": 40,
        "content": """
פייתון יודעת לחשב!

- `+` חיבור, `-` חיסור
- `*` כפל, `/` חילוק
- `**` חזקה, `%` שארית

```
print(7 + 3)
print(6 * 7)
print(2 ** 10)
```
""",
        "example": "apples = 12\nkids = 4\nprint(apples / kids)\nprint(apples % 5)",
        "challenge": "יש 24 שעות ביום ו־60 דקות בשעה. הדפיסו כמה דקות יש ביום אחד.",
        "starter": "hours = 24\nminutes = 60\n",
        "expected": "1440",
        "hint": "print(hours * minutes)",
    },
    {
        "title": "מחרוזות – משחקים עם טקסט", "emoji": "🔤", "xp": 50,
        "content": """
טקסט בפייתון נקרא **מחרוזת** (string). אפשר לחבר מחרוזות עם `+` ואפילו להכפיל אותן עם `*`!

```
print("הי" + " " + "שם")
print("ha" * 3)
```

הדרך הכי נוחה לשלב משתנים בתוך טקסט היא f-string:

```
name = "נועם"
print(f"שלום {name}!")
```
""",
        "example": 'word = "Python"\nprint(word.upper())\nprint(len(word))\nprint("⭐" * 5)',
        "challenge": "יש משתנה `hero` עם הערך `\"Batman\"`. הדפיסו: **I am Batman**  (בעזרת f-string)",
        "starter": 'hero = "Batman"\n',
        "expected": "I am Batman",
        "hint": 'print(f"I am {hero}")',
    },
    {
        "title": "קלט – לשאול את המשתמש", "emoji": "💬", "xp": 40,
        "content": """
עם `input` התוכנית יכולה **לשאול שאלה** ולקבל תשובה מהמשתמש.

```
name = input("איך קוראים לך? ")
print(f"נעים מאוד {name}!")
```

כשתריצו – תקפוץ חלונית לכתיבת התשובה.

שימו לב: `input` תמיד מחזיר טקסט. כדי לקבל מספר משתמשים ב־`int(...)`:

```
age = int(input("בן/בת כמה את/ה? "))
print(age + 1)
```
""",
        "example": 'name = input("איך קוראים לך? ")\nprint(f"שלום {name}, ברוכים הבאים לקוד צעיר!")',
        "challenge": "כתבו תוכנית ששואלת מה הצבע האהוב עליכם ומדפיסה משפט שכולל אותו. (כל תוכנית שרצה ומדפיסה משהו – עוברת!)",
        "starter": 'color = input("מה הצבע האהוב עליך? ")\n',
        "expected": "",
        "hint": 'print(f"גם אני אוהב {color}!")',
    },
    {
        "title": "תנאים – if / else", "emoji": "🔀", "xp": 60,
        "content": """
לפעמים התוכנית צריכה **להחליט**. בשביל זה יש `if`:

```
age = 12
if age >= 10:
    print("אפשר לעלות למתקן!")
else:
    print("עוד קצת לגדול 🙂")
```

- שימו לב לנקודתיים `:` בסוף השורה
- והרווח בתחילת השורה (הזחה) – הוא מראה מה שייך לתנאי
- השוואות: `==` שווה, `!=` שונה, `<` `>` `<=` `>=`
""",
        "example": 'temp = 31\nif temp > 30:\n    print("חם! 🥵")\nelif temp > 15:\n    print("נעים 😎")\nelse:\n    print("קר! 🥶")',
        "challenge": "המשתנה `number` שווה 7. אם הוא זוגי הדפיסו **even**, אחרת הדפיסו **odd**.",
        "starter": "number = 7\n",
        "expected": "odd",
        "hint": "number % 2 == 0 בודק אם המספר זוגי",
    },
    {
        "title": "לולאת for – לחזור על דברים", "emoji": "🔁", "xp": 60,
        "content": """
מתכנתים לא אוהבים לכתוב את אותו דבר 100 פעמים. בשביל זה יש **לולאות**!

```
for i in range(5):
    print("פייתון זה כיף!")
```

`range(5)` נותן את המספרים 0,1,2,3,4. אפשר גם `range(1, 11)` – מ־1 עד 10.
""",
        "example": "for i in range(1, 6):\n    print(\"⭐\" * i)",
        "challenge": "הדפיסו את המספרים מ־1 עד 5, כל מספר בשורה נפרדת.",
        "starter": "",
        "expected": "1\n2\n3\n4\n5",
        "hint": "for n in range(1, 6):\n    print(n)",
    },
    {
        "title": "לולאת while ומשחק ניחושים", "emoji": "🎯", "xp": 70,
        "content": """
לולאת `while` ממשיכה **כל עוד** התנאי נכון:

```
count = 3
while count > 0:
    print(count)
    count = count - 1
print("שיגור! 🚀")
```

עם `import random` אפשר לבחור מספר אקראי – ככה בונים משחקים:

```
import random
secret = random.randint(1, 10)
```
""",
        "example": 'import random\nsecret = random.randint(1, 10)\nguess = 0\nwhile guess != secret:\n    guess = int(input("נחשו מספר בין 1 ל־10: "))\n    if guess < secret:\n        print("גבוה יותר ⬆")\n    elif guess > secret:\n        print("נמוך יותר ⬇")\nprint("ניצחת! 🎉")',
        "challenge": "כתבו ספירה לאחור עם while מ־5 עד 1, ואחר כך הדפיסו **Go!**",
        "starter": "n = 5\n",
        "expected": "5\n4\n3\n2\n1\nGo!",
        "hint": "while n > 0:  ← ובתוך הלולאה print(n) ואז n = n - 1",
    },
    {
        "title": "רשימות", "emoji": "📋", "xp": 70,
        "content": """
**רשימה** שומרת הרבה ערכים ביחד, בתוך סוגריים מרובעים:

```
fruits = ["תפוח", "בננה", "ענבים"]
print(fruits[0])      # האיבר הראשון!
fruits.append("מנגו") # הוספה
print(len(fruits))    # כמה יש
```

ואפשר לעבור על כל הרשימה עם for:

```
for f in fruits:
    print(f)
```
""",
        "example": 'scores = [90, 75, 100, 60]\nprint(max(scores))\nprint(sum(scores))\nscores.sort()\nprint(scores)',
        "challenge": "יש רשימה `nums = [3, 8, 1, 6]`. הדפיסו את הסכום שלה.",
        "starter": "nums = [3, 8, 1, 6]\n",
        "expected": "18",
        "hint": "sum(nums)",
    },
    {
        "title": "פונקציות – להמציא פקודות", "emoji": "🧩", "xp": 80,
        "content": """
**פונקציה** היא פקודה שאנחנו ממציאים בעצמנו עם `def`:

```
def hello(name):
    print(f"שלום {name}!")

hello("מאיה")
hello("יוסי")
```

פונקציה יכולה גם **להחזיר** תשובה עם `return`:

```
def double(x):
    return x * 2

print(double(21))
```
""",
        "example": 'def stars(n):\n    return "⭐" * n\n\nfor i in range(1, 4):\n    print(stars(i))',
        "challenge": "כתבו פונקציה `square(x)` שמחזירה את x בריבוע, והדפיסו את `square(9)`.",
        "starter": "def square(x):\n    \n\nprint(square(9))\n",
        "expected": "81",
        "hint": "return x * x",
    },
    {
        "title": "מילונים", "emoji": "📖", "xp": 80,
        "content": """
**מילון** (dictionary) שומר זוגות של מפתח ← ערך, כמו ספר טלפונים:

```
ages = {"דנה": 10, "עומר": 12}
print(ages["עומר"])
ages["נועה"] = 9
```

עוברים על מילון כך:

```
for name, age in ages.items():
    print(name, age)
```
""",
        "example": 'pet = {"name": "רקס", "type": "כלב", "age": 3}\nfor key, value in pet.items():\n    print(f"{key}: {value}")',
        "challenge": "יש מילון `prices = {\"pizza\": 40, \"cola\": 8}`. הדפיסו כמה עולות פיצה ושתי קולות ביחד.",
        "starter": 'prices = {"pizza": 40, "cola": 8}\n',
        "expected": "56",
        "hint": 'prices["pizza"] + 2 * prices["cola"]',
    },
    {
        "title": "פרויקט מסכם: אבן נייר ומספריים", "emoji": "✂️", "xp": 120,
        "content": """
הגיע הזמן לחבר הכול! נבנה משחק **אבן, נייר ומספריים** נגד המחשב.

נשתמש ב:
- `random.choice` – המחשב בוחר
- `input` – אתם בוחרים
- `if / elif / else` – מי ניצח?
- `while` – משחקים שוב ושוב

הריצו את הדוגמה, ואז שפרו אותה: הוסיפו ניקוד, או אפשרות לצאת עם "סוף".
""",
        "example": 'import random\noptions = ["אבן", "נייר", "מספריים"]\nwins = {"אבן": "מספריים", "נייר": "אבן", "מספריים": "נייר"}\n\nfor round in range(3):\n    me = input("אבן / נייר / מספריים? ")\n    pc = random.choice(options)\n    print(f"המחשב בחר: {pc}")\n    if me == pc:\n        print("תיקו 🤝")\n    elif wins.get(me) == pc:\n        print("ניצחת! 🎉")\n    else:\n        print("המחשב ניצח 🤖")',
        "challenge": "כתבו פונקציה `winner(a, b)` שמחזירה `\"a\"` אם a מנצח, `\"b\"` אם b מנצח, או `\"tie\"`. הדפיסו `winner(\"rock\", \"scissors\")`.",
        "starter": 'def winner(a, b):\n    beats = {"rock": "scissors", "paper": "rock", "scissors": "paper"}\n    \n\nprint(winner("rock", "scissors"))\n',
        "expected": "a",
        "hint": 'if a == b: return "tie"  ואז  if beats[a] == b: return "a"',
    },
]
