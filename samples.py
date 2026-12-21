"""Paragraphs written for this project, one per line."""

SAMPLES = """\
周末我花了两天时间写了一个小小的 web server，用的是 Python 标准库里的 asyncio。一开始它很慢，后来我发现每个 request 都在重新打开同一个文件，于是加了一个简单的 cache，速度马上快了十倍。朋友问我：“为什么不用 framework？”我说：“因为我想知道里面到底发生了什么。”
杭州的秋天很短。桂花开了一个星期，整条街都是香的；然后下了一场雨，香味就没有了。我住的地方离西湖（West Lake）不远，走路大概二十分钟。早上六点出门，湖边只有几个跑步的人，还有一位老先生在写字：他用的是一支很大的毛笔，蘸的是水，写完最后一个字，第一个字已经干了。
The word “kinsoku” is Japanese, but the rule is shared: 句号、逗号和右括号不能放在一行的开头，左括号和左引号不能放在一行的末尾。In English you never think about this, because the period is glued to the word before it. 中文里每个标点都自己占一格，所以排版软件必须知道这些规则，不然页面会很难看……
我们的团队有五个人，分布在上海、Berlin 和 San Francisco。开会的时候总有人要早起，总有人要熬夜，所以我们约定：能写下来的事情就不开会。每个 pull request 都要说明三件事：改了什么、为什么改、怎么验证。半年以后，新来的同事说，读这些记录比读 documentation 有用得多！
学习一门语言，最难的不是语法（grammar），而是那些没有人告诉你的习惯。比如“随便”这个词：别人问你想吃什么，你说“随便”，他并不会觉得轻松。My teacher once said that a dictionary gives you the meaning, and only a dinner gives you the use. 这句话我记了很多年，后来才真正明白。
""".splitlines()
