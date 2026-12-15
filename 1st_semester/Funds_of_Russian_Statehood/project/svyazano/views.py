"""Вёрстка игровой доски и автономного отчёта. Все расчёты выполняет engine."""
from html import escape as esc

from content import (ACTIONS, BRIEFS, DOCUMENTS, EXCHANGE, FIELDS, GOALS, LAYERS,
                     PLACES, QUESTIONS, RESEARCH, STAGES, STATS)
from engine import (SIZE, TARGET, PRIMARY_CAP, SECONDARY_CAP, compare, current,
                    outcome, support, surprise)

PATHS = {
    "arrow": "M4 12h16m-7-7 7 7-7 7",
    "back": "M20 12H4m7 7-7-7 7-7",
    "guide": "M12 6Q7 2 2 4v15q5-2 10 2 5-4 10-2V4q-5-2-10 2v15",
    "0": "M12 6Q7 2 2 4v15q5-2 10 2 5-4 10-2V4q-5-2-10 2v15",
    "1": "M12 2l10 5v10l-10 5-10-5V7ZM2 7l10 5 10-5M12 12v10M7 4.5l10 5",
    "2": "M2 3h15v10H8l-5 4v-4H2ZM10 16v2h5l5 4v-4h2V8h-2",
    "people": "M6 17v-1a6 6 0 0 1 12 0v1M9 6a3 3 0 1 0 6 0 3 3 0 1 0-6 0M3 8a2 2 0 1 0 4 0 2 2 0 1 0-4 0M17 8a2 2 0 1 0 4 0 2 2 0 1 0-4 0M2 17v-1q0-4 4-4M22 17v-1q0-4-4-4",
    "check": "M4 12l5 5L20 6", "close": "M5 5l14 14M19 5 5 19",
    "lock": "M5 10h14v11H5zM8 10V7a4 4 0 0 1 8 0v3M12 14v3",
    "event": "M12 1l2.9 7.6L23 12l-8.1 3.2L12 23 9 15.2 1 12l8-3.4Z",
    "download": "M12 3v12m-5-5 5 5 5-5M3 16v5h18v-5",
    "export": "M13 4h7v7M20 4 9 15M9 5H4v15h15v-5",
    "again": "M3 5v6h6M3 11a9 9 0 1 1 2 7",
    "source": "M4 2h11l5 5v15H4zM14 2v6h6M8 12h8M8 16h6",
    "save": "M4 3h13l4 4v14H3V3ZM8 3v6h8V3M7 21v-8h10v8",
    "clock": "M12 2a10 10 0 1 0 0 20 10 10 0 1 0 0-20M12 6v6l4 2",
    "thread": "M2 18C7 17 10 3 14 7 20 12 4 21 9 12 13 5 17 14 22 5M17 5h5v5",
    "team0": "M20 12a8 8 0 1 1-16 0 8 8 0 1 1 16 0M5 9c-9 10 0 11 8 6s13-13 3-10",
    "team1": "M6 21 9 9h6l3 12M4 21h16M8 9V5l4-3 4 3v4ZM3 4l2 1m16-1-2 1M9 14h6",
    "team2": "M2 7q2-4 5 0t5 0 5 0 5 0M2 12q2-4 5 0t5 0 5 0 5 0M2 17q2-4 5 0t5 0 5 0 5 0",
}

LOGO = """<svg class="logo" viewBox="0 0 64 44" aria-hidden="true">
<path d="M9 33Q31 -20 55 31Q25 48 9 33Z" fill="none" stroke="#1b282a" stroke-width="4"/>
<circle cx="10" cy="31" r="9" fill="#2045b5"/><circle cx="32" cy="9" r="9" fill="#00806a"/>
<circle cx="54" cy="31" r="9" fill="#de4a25"/></svg>"""
NOTE = "Учебная модель. Все баллы и результаты условны. Они не предсказывают трудоустройство."


def icon(name, size=20):
    d = PATHS[str(name)]
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
            'stroke="currentColor" stroke-width="1.85" stroke-linecap="round" '
            f'stroke-linejoin="round" aria-hidden="true"><path d="{d}"/></svg>')


def btn(command, label, style="primary", symbol="arrow"):
    end = icon(symbol) if symbol else ""
    return f'<button type="submit" class="btn {style}" name="cmd" value="{command}">{label}{end}</button>'


def pop(which, label, symbol, style="text"):
    return f'<button type="button" class="btn {style}" data-modal="{which}">{icon(symbol)}{label}</button>'


def title(kicker, heading, desc=""):
    lead = f'<p class="lead">{desc}</p>' if desc else ""
    return f'<section class="title"><div class="eyebrow">{kicker}</div><h1>{heading}</h1>{lead}</section>'


def sources():
    def links(docs):
        return "".join(f'<li><a href="{esc(url)}" target="_blank" rel="noopener noreferrer">'
                       f'{esc(name)} {icon("export", 16)}</a><p>{esc(note)}</p></li>' for name, note, url in docs)
    return f"""
    <section class="prose">
    <h3>Как связаны страна и результат</h3>
    <p>Меняется содержание подготовки во втором раунде и вид поддержки в третьем.
    У каждой локации одинаковый максимум дополнительных баллов. Школьное окружение
    задаётся для места за столом, спрос при выпуске зависит от направления и кода партии.</p>
    <p>Для каждой локации взят один пример программы. В действительности круг участников и условия различаются.
    Школьные ситуации, подготовка, спрос, события, награды и порог победы придуманы для игры.
    Ни один коэффициент не получен из опроса.</p>
    <h3>Программы и документы</h3><ol>{links(DOCUMENTS)}</ol>
    <h3>Исследования</h3><ol>{links(RESEARCH)}</ol>
    <p>Внешние ссылки открываются отдельно. Для самой партии интернет не нужен.</p></section>"""


def instructions():
    return """
    <div class="prose">
    <h3>Игра на одном устройстве</h3>
    <p>У каждого своя группа из 12 человек. Настройте её и попробуйте вместе довести
    до цели хотя бы 9 человек в каждой группе. Перед каждым из четырёх раундов обсудите условия.
    Затем по очереди выберите действие и адресата Нити, скрывая экран от остальных.</p>
    <h3>Два решения за ход</h3>
    <p>Занятие даёт 2 знания, проект даёт 2 опыта, обмен даёт 2 связи.
    Ваша Нить добавляет другой группе 1 единицу того же ресурса за счёт игры.
    Нити двух групп складываются. Показанный на карточке бонус вы получаете при совпадении действия.</p>
    <p>Если хотя бы две группы выбрали «Обмен» в одном раунде, со следующего раунда
    любой «Обмен» даёт ещё 1 знание до конца игры.</p>
    <h3>Что зависит от случая</h3>
    <p>После закрытия трёх ходов открывается общая карта. Для каждого из трёх действий
    есть карта +1 и карта −1. Эффект относится только к выбравшим это действие.
    Переданные Нити от события не меняются. Тот же код партии воспроизводит те же карты.</p>
    <h3>Как читать результат</h3>
    <p>У каждой цели два ресурса. Засчитывается до 7 единиц главного и до 5 второго.
    Их сумма равна числу выпускников на выбранном пути. Каждая единица третьего ресурса
    помогает одному из оставшихся найти смежную работу. Остальные продолжают поиск.</p>
    <p>Например, для работы в компании 6 опыта и 4 знания дают 10 из 12.
    Если есть 1 связь, ещё один найдёт смежную работу и один останется в поиске.</p>
    </div>"""


def modal(key, label, body):
    return f"""<dialog id="{key}" aria-labelledby="heading-{key}"><div class="modal-top">
    <h2 id="heading-{key}">{label}</h2><button class="dismiss" type="button" data-close aria-label="Закрыть">{icon("close")}</button>
    </div><div class="modal-body">{body}</div></dialog>"""


def shell(body, game, ticket, error=""):
    active = game.phase != "home"
    tools = pop("help", "Как играть", "guide") + pop("refs", "Источники", "source")
    if active:
        tools += pop("exit", "В меню", "close")
    else:
        tools += pop("stop", "Выход", "close")
    token = f'<input type="hidden" name="ticket" value="{ticket}">'
    exit_box = modal("exit", "Вернуться в меню?", f"""
        <p>Текущая партия завершится. В финале можно сохранить её отчёт.</p>
        <form action="/play" method="post" class="bar">{token}
        <button type="button" class="btn outline" data-close>Остаться</button>
        {btn("home", "В меню", "primary", None)}</form>""") if active else modal(
            "stop", "Закрыть игру?", f"""<p>Для новой партии потребуется снова запустить программу.</p>
            <form action="/play" method="post" class="bar">{token}
            <button type="button" class="btn outline" data-close>Остаться</button>
            {btn("stop", "Закрыть игру", "primary", None)}</form>""")
    help_box = modal("help", "Памятка игрока", f"""
        <div class="bar help-links"><a href="/assets/guide.png" target="_blank" rel="noopener">Увеличить {icon("export", 16)}</a>
        <a href="/assets/guide.png" download="Svyazano-guide.png">Скачать PNG {icon("download",16)}</a></div>
        <details><summary>Читать правила текстом</summary>{instructions()}</details>
        <img src="/assets/guide.png" alt="Памятка для троих. Полный текст доступен выше." class="poster" loading="lazy">""")
    err = f'<p role="alert" class="error">{esc(error)}</p>' if error else ""
    code = f'Код партии &nbsp; <b>{game.seed}</b>' if game.phase not in ("home", "setup") else "Версия 1.0"
    return f"""<!doctype html><html lang="ru"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta name="theme-color" content="#fcf6e8"><meta name="referrer" content="no-referrer">
    <title>СВЯЗАНО · Игра для троих</title>
    <link rel="stylesheet" href="/assets/game.css"><script defer src="/assets/game.js"></script></head>
    <body><div class="wrap"><header><div class="brand">{LOGO}СВЯЗАНО</div>
    <nav>{tools}</nav></header><main>{err}
    <form method="post" action="/play" id="board" autocomplete="off">{token}{body}</form></main>
    <footer><span>{NOTE}</span><span>{code}</span></footer></div>
    {help_box}{modal("refs","На чём основана игра",sources())}{exit_box}</body></html>"""


def home(game):
    return f"""
    <section class="cover">
    <div class="pitch">
    <div class="eyebrow">Игра о выборе профессии</div>
    <h1>СВЯЗАНО</h1>
    <p>Три группы проходят путь от школы до первой работы. Сможете помочь друг другу, когда возможности у всех разные?</p>
    <div class="meta"><span>{icon("people")}3 игрока</span><span>{icon("again")}4 раунда</span><span>{icon("clock")}20–30 минут</span></div>
    <div class="bar">{btn("setup","Начать игру")}{pop("help","Как играть","guide","outline")}</div>
    <a class="example" href="/example" target="_blank" rel="noopener">Посмотреть пример партии {icon("export",16)}</a></div>
    <img class="cover-art" src="/assets/table.png" alt="Три студента за одним столом делятся идеями."></section>
    <section class="banner"><strong>9 из 12</strong><span>Вместе вы побеждаете, если в каждой группе хотя бы девять выпускников достигнут выбранной цели.</span></section>"""


def badge(i, size=22):
    return f'<span class="badge t{i}">{icon(f"team{i}",size)}</span>'


def nameplate(i, g):
    return f"""<div class="plate">{badge(i)}<div><h3>{esc(g.name)}</h3>
    <p>{PLACES[g.place]} · {FIELDS[g.field].title}</p></div></div>"""


def drop(label, key, values, selected):
    options = "".join(f'<option value="{i}"{" selected" if i == selected else ""}>{esc(v)}</option>'
                      for i, v in enumerate(values))
    return f'<label class="control">{label}<select name="{key}">{options}</select></label>'


def goal_chips(goal):
    return (f'<span class="chip s{goal.primary}">{STATS[goal.primary]} до {PRIMARY_CAP}</span>'
            f'<span class="chip s{goal.secondary}">{STATS[goal.secondary]} до {SECONDARY_CAP}</span>')


def setup(game):
    cards = []
    for i, g in enumerate(game.groups):
        notes = "".join(f'<div class="preview" data-goal="{n}"{"" if n==g.goal else " hidden"}>'
                        f'<div class="chips">{goal_chips(v)}</div><p>{v.note}</p></div>'
                        for n, v in enumerate(GOALS))
        cards.append(f"""
        <section class="panel t{i} config">
        <div class="line">{badge(i)}<strong>Игрок {i+1}</strong></div>
        <label class="control">Название группы<input name="name{i}" maxlength="18" required value="{esc(g.name)}"></label>
        {drop("Локация",f"place{i}",PLACES,g.place)}
        {drop("Направление",f"field{i}",[f.title for f in FIELDS],g.field)}
        {drop("Карьерная цель",f"goal{i}",[v.title for v in GOALS],g.goal)}
        {notes}</section>""")
    return title("Подготовка", "Соберите три группы",
                 "У каждого по 12 человек. Выберите цель и запомните два нужных ресурса. Для победы каждой группе нужно набрать минимум 9 из 12.") + f"""
        <div class="cols">{"".join(cards)}</div>
        <div class="setup-end"><div class="seed"><label for="seed">Код партии</label>
        <input id="seed" name="seed" type="text" inputmode="numeric" pattern="[0-9]{{1,8}}" value="{game.seed}" maxlength="8" required>
        <button type="button" class="btn text" id="shuffle">{icon("again",17)} Сменить</button>
        <p>Одинаковый код повторяет события. Группы могут выбрать одну локацию.</p></div>
        {btn("start","К первому раунду")}</div>"""


def track(r):
    labels = []
    for k, stage in enumerate(STAGES):
        state = "now" if r == k else "past" if k < r else ""
        number = icon("check",16) if k < r else str(k+1)
        here = ' aria-current="step"' if k == r else ""
        labels.append(f'<li class="{state}"{here}><i>{number}</i><span>{stage}</span></li>')
    return f'<ol class="track">{"".join(labels)}</ol>'


def stats_line(values, before=None):
    chips = []
    for s, value in enumerate(values):
        extra = ""
        if before is not None and value != before[s]:
            extra = f'<small>+{value-before[s]}</small>'
        chips.append(f'<span class="chip s{s}">{STATS[s]} <b>{value}</b>{extra}</span>')
    return f'<div class="chips">{"".join(chips)}</div>'


def progress(g, stats, compact=False):
    goal = GOALS[g.goal]
    parts = []
    for stat, cap in ((goal.primary, PRIMARY_CAP), (goal.secondary, SECONDARY_CAP)):
        counted = min(stats[stat], cap)
        parts.append(f'<div class="meter s{stat}"><div><span>{STATS[stat]}</span><b>{counted} / {cap}</b></div>'
                     f'<progress value="{counted}" max="{cap}" aria-label="{STATS[stat]}"></progress></div>')
    return f'<div class="meters{" compact" if compact else ""}">{"".join(parts)}</div>'


def condition(card, r):
    return f"""<div class="condition"><div class="eyebrow">{LAYERS[r]}</div>
    <h3>{card.title}</h3><p>{card.story}</p>
    <span class="chip s{card.action}">{icon(card.action,17)}{ACTIONS[card.action]} &nbsp;+{card.amount}</span></div>"""


def brief(game):
    r, hist = len(game.played), game.history()
    cards = []
    for i, g in enumerate(game.groups):
        now = current(hist, i)
        offer = support(g, i, r, game.seed)
        cards.append(f"""<section class="panel t{i}">
        {nameplate(i, g)}<div class="goal">{GOALS[g.goal].title}</div>
        {progress(g,now)}{condition(offer,r)}</section>""")
    extra = btn("adjust","Изменить группы","text",None) if r == 0 else ""
    if hist and hist[-1].club_open:
        hint = "Клуб открыт. Каждый «Обмен» дополнительно даёт 1 знание."
    elif r < 3:
        hint = "Два «Обмена» в раунде откроют Клуб для всех со следующего хода."
    else:
        hint = "Последний раунд. Проверьте, где до цели не хватает одной Нити."
    return track(r) + title(f"Раунд {r+1} из 4  /  Обсудите вместе", STAGES[r], BRIEFS[r]) + f"""
        <div class="cols">{"".join(cards)}</div>
        <div class="foot-actions"><div class="hint">{icon("thread",26)}<span>{hint}</span></div>
        <div class="bar">{extra}{btn("turn","Ход группы «"+esc(game.groups[0].name)+"»")}</div></div>"""


def between(game):
    r, n = len(game.played), len(game.pending)
    labels = "".join(f'<span class="seal t{i}">{icon("lock",18) if i < n else badge(i,18)}'
                     f'{esc(g.name)}</span>' for i, g in enumerate(game.groups))
    if n == 3:
        label, detail = "Соберитесь у экрана", "Все три хода закрыты. Теперь можно открыть общее событие и увидеть, как распределились Нити."
        action = btn("reveal", "Открыть итоги")
        mark = icon("people",52)
    else:
        label = f'Передайте ход группе «{esc(game.groups[n].name)}»'
        detail = "Предыдущий выбор скрыт. Когда остальные отвернутся, откройте свой ход."
        action = btn("turn", "Открыть мой ход")
        mark = badge(n,44)
    return track(r) + f"""
    <section class="between"><div class="big-mark">{mark}</div>
    {title(f"Раунд {r+1}  /  {STAGES[r]}",label,detail)}
    <div class="seals">{labels}</div>{action}</section>"""


def turn(game):
    r, i, hist = len(game.played), len(game.pending), game.history()
    g = game.groups[i]
    offer = support(g, i, r, game.seed)
    club = hist and hist[-1].club_open
    options = []
    for a, story in enumerate(FIELDS[g.field].tasks[r]):
        bonus = offer.amount if offer.action == a else 0
        tag = f'<span class="boost">включая бонус +{bonus}</span>' if bonus else ""
        if club and a == EXCHANGE:
            tag += '<span class="boost">Клуб · знания +1</span>'
        options.append(f"""<label class="pick s{a}">
          <input type="radio" name="action" value="{a}" required>
          <span class="choice"><span class="opt-title">{icon(a,28)}{ACTIONS[a]}<i></i></span>
          <span class="story">{story}</span><span class="reward">{STATS[a]} +{2+bonus}</span>{tag}</span>
          </label>""")
    recipients = []
    for j, other in enumerate(game.groups):
        if i == j:
            continue
        recipients.append(f"""
        <label class="pick t{j} receiver"><input type="radio" name="to" value="{j}" required>
        <span class="choice"><span class="opt-title">{badge(j,20)}{esc(other.name)}<i></i></span>
        {progress(other,current(hist,j),True)}</span></label>""")
    return track(r) + f"""
        <div class="personal t{i}">{nameplate(i,g)}
        <div><b>{GOALS[g.goal].title}</b>{progress(g,current(hist,i),True)}</div>
        <div>{stats_line(current(hist,i))}<small>Все накопленные ресурсы</small></div></div>
        <div class="move-head">{title(f"Личный ход {i+1} из 3", QUESTIONS[r])}
        <p class="opportunity"><b>{offer.title}</b><br>{offer.story}</p></div>
        <fieldset><legend><b>1</b>Выберите действие</legend>
        <div class="cols">{"".join(options)}</div></fieldset>
        <fieldset><legend><b>2</b>Кому передать Нить?</legend>
        <p id="gift" aria-live="polite">Другая группа получит +1 к ресурсу вашего действия. Вы ничего не теряете.</p>
        <div class="pair">{"".join(recipients)}</div></fieldset>
        <div class="foot-actions"><p class="hint">{icon("lock")}<span>После подтверждения изменить ход нельзя. Событие откроется после всех ходов.</span></p>
        {btn("move","Подтвердить ход")}</div>"""


def sign(n):
    return f"+{n}" if n > 0 else str(n).replace("-", "−")


def event_line(r, seed, stage):
    card = surprise(r, seed)
    if stage.club_before:
        club = "Клуб действовал. За каждый «Обмен» начислено ещё 1 знание."
    elif r == 3:
        club = "Ходы завершены. Новых раундов для Клуба уже нет."
    elif stage.club_open:
        club = "Открылся Клуб! Со следующего раунда «Обмен» даёт ещё 1 знание всем, кто его выберет."
    else:
        club = "Клуб пока закрыт. Чтобы он открылся, нужны хотя бы два «Обмена» в одном раунде."
    affected = sum(row.move.action == card.action for row in stage.rows)
    who = f"Затронуто групп — {affected}." if affected else "Никто не выбрал это действие."
    return f"""<div class="event-box">{icon("event",34)}
        <div><h3>{card.text}</h3>
        <p>Только для действия «{ACTIONS[card.action]}» · {STATS[card.action].lower()} {sign(card.change)}. {who}</p></div>
        </div><p class="club">{icon("thread",23)}{club}</p>"""


def round_cards(game, stage, r):
    cards = []
    for i, (g, row) in enumerate(zip(game.groups, stage.rows)):
        a, j = row.move
        log = "".join(f'<li><span>{esc(item.reason)}</span><b class="s{item.stat}">'
                      f'{STATS[item.stat]} {sign(item.amount)}</b></li>' for item in row.entries)
        card = support(g, i, r, game.seed)
        missed = "" if a == card.action else f'<p class="muted">Бонус «{card.title}» давало действие «{ACTIONS[card.action]}».</p>'
        now = outcome(g, row.after).on_goal
        then = outcome(g, row.before).on_goal
        cards.append(f"""<section class="panel t{i} ledger">
            {nameplate(i,g)}
            <p class="task">{FIELDS[g.field].tasks[r][a]}</p>
            <p class="thread">{icon("thread")}Нить группе «{esc(game.groups[j].name)}» · {STATS[a].lower()} +1</p>
            <ul class="ledger-list">{log}</ul>{missed}
            <div class="sum">{stats_line(row.after)}
            <div class="line"><strong>К цели</strong><b>{then} → {now} из 12</b></div></div></section>""")
    return f'<div class="cols">{"".join(cards)}</div>'


def report(game):
    r = len(game.played) - 1
    stage = game.history()[-1]
    command = "К финалу" if r == 3 else f"Дальше · {STAGES[r+1]}"
    return (track(r) + title(f"Раунд {r+1} из 4  /  Результаты", STAGES[r])
            + event_line(r,game.seed,stage) + round_cards(game,stage,r)
            + f'<div class="foot-actions"><p class="hint">Внизу карточек показаны накопленные ресурсы и продвижение к цели.</p>{btn("next",command)}</div>')


def people(out):
    def one(j):
        kind = "hit" if j < out.on_goal else "alt" if j < out.on_goal + out.related else "open"
        return f'<span class="{kind}"><svg viewBox="0 0 18 29"><circle cx="9" cy="5.5" r="4.3"/><path d="M2 28V18a7 7 0 1 1 14 0v10Z"/></svg></span>'
    return '<div class="people" aria-hidden="true">' + "".join(one(j) for j in range(SIZE)) + '</div>'


def explanation(g, stats, out):
    goal = GOALS[g.goal]
    a, b = goal.primary, goal.secondary
    remaining = 3 - a - b
    main, extra = min(stats[a], PRIMARY_CAP), min(stats[b], SECONDARY_CAP)
    text = (f'За ресурс «{STATS[a]}» группа получила {main} из {PRIMARY_CAP}, '
            f'за «{STATS[b]}» ещё {extra} из {SECONDARY_CAP}.')
    if out.on_goal < TARGET:
        gap = TARGET - out.on_goal
        need = []
        for k, cap in ((a,PRIMARY_CAP),(b,SECONDARY_CAP)):
            if stats[k] < cap:
                need.append(f'{STATS[k].lower()} +{min(gap,cap-stats[k])}')
                gap -= min(gap,cap-stats[k])
            if not gap:
                break
        text += " Один способ достичь девяти — " + " и ".join(need) + "."
    elif out.on_goal == SIZE:
        text += " Оба ресурса достигли предела. Вся группа на выбранном пути."
    else:
        text += f" Порог в {TARGET} достигнут."
    if out.on_goal < SIZE:
        text += f" Для смежной работы учтён ресурс «{STATS[remaining]}» ({stats[remaining]})."
    return text


def final_card(i, g, values):
    out = outcome(g, values)
    ok = out.on_goal >= TARGET
    state = "Цель достигнута" if ok else f"До цели ещё {TARGET-out.on_goal}"
    return f"""<section class="panel t{i} finish">
        {nameplate(i,g)}
        <p class="goal">{GOALS[g.goal].title}</p>
        <div class="line"><div class="big">{out.on_goal}<small> / 12</small></div>
        <b class="status {"won" if ok else ""}">{state}</b></div>
        {people(out)}
        <ul class="distribution">
        <li><span><i class="hit"></i>На выбранном пути</span><strong>{out.on_goal}</strong></li>
        <li><span><i class="alt"></i>Смежная работа</span><strong>{out.related}</strong></li>
        <li><span><i class="open"></i>Продолжают поиск</span><strong>{out.searching}</strong></li>
        </ul>
        <p class="example-job">Пример по профилю<br><b>{FIELDS[g.field].jobs[g.goal]}</b></p>
        {stats_line(values)}<p class="why">{explanation(g,values,out)}</p>
    </section>"""


def grid_table(groups, rows, highlight=False):
    heads = "".join(f'<th class="t{i}" scope="col">{esc(g.name)}</th>' for i,g in enumerate(groups))
    values = []
    for k, (label, scores) in enumerate(rows):
        cols = []
        for i, score in enumerate(scores):
            if highlight:
                chosen = groups[i].place == k
                css = "actual" if chosen else ""
                cell = str(score) + (" •" if chosen else "")
            else:
                css = "positive" if score > 0 else "negative" if score < 0 else ""
                cell = sign(score)
            cols.append(f'<td class="{css}">{cell}</td>')
        values.append(f'<tr><th scope="row">{label}</th>{"".join(cols)}</tr>')
    return f'<div class="table-wrap"><table><thead><tr><th scope="col">{"Локация" if highlight else "Фактор"}</th>{heads}</tr></thead><tbody>{"".join(values)}</tbody></table></div>'


def tables(game):
    effects, places = compare(game.groups,game.seed,game.played)
    labels = [("Школьное окружение",effects["school"]), ("Подготовка",effects["prep"]),
              ("Господдержка",effects["public"]), ("Рынок труда",effects["market"]),
              ("Нити и Клуб",effects["network"]), ("События",effects["event"])]
    return f"""
    <section class="analysis"><h2>Что изменило результат?</h2>
    <p>Для каждого фактора игра повторила партию без него. В таблице показана разница в числе выпускников на выбранном пути.
    Например, +2 означает, что без этого фактора до цели дошли бы на два человека меньше.</p>
    {grid_table(game.groups,labels)}
    <p class="muted">Ноль возможен, если бонус не сработал, помог смежной работе или ресурс уже достиг предела. Разницы нельзя складывать, поскольку эффекты пересекаются.</p></section>
    <section class="analysis"><h2>А если сменить локацию?</h2>
    <p>Сохраняем те же цели, действия, Нити и случайные события. Заменяем только подготовку и программу поддержки во втором и третьем раундах.
    Точка отмечает фактический выбор группы. В ячейках указано число выпускников из 12 на выбранном пути.</p>
    {grid_table(game.groups,list(zip(PLACES,places)),True)}
    <p class="muted">Для каждого места выбран один учебный сюжет. Сравнение показывает, каким решениям подошли его условия. Делать выводы об уровне стран по этим числам нельзя.</p></section>"""


def final(game, standalone=False):
    hist = game.history()
    results = [current(hist,i) for i in range(3)]
    groups = game.groups
    counts = [outcome(g,results[i]).on_goal for i,g in enumerate(groups)]
    achieved = sum(n >= TARGET for n in counts)
    headline = "Общая победа!" if achieved == 3 else "Итоги выпуска"
    panel = title(f"Финал  /  Код партии {game.seed}",headline)
    panel += f"""<div class="banner"><strong>{sum(counts)} из 36</strong><span>Столько выпускников вышло на выбранный путь.
        Групп с результатом не ниже {TARGET} из {SIZE} — <b>{achieved} из 3</b>.</span></div>"""
    actions = "" if standalone else f"""<div class="bar result-links">
        <a class="btn primary" href="/report" download>{icon("download")} Скачать отчёт</a>
        {btn("again","Те же условия","outline","again")}
        {btn("edit","Изменить группы и код","outline",None)}</div>"""
    panel += actions + '<div class="cols">' + "".join(final_card(i,g,results[i]) for i,g in enumerate(groups)) + '</div>'
    panel += tables(game)
    panel += '<section class="journal"><h2>Все четыре раунда</h2>'
    for r, stage in enumerate(hist):
        caption = f'{r+1}. {STAGES[r]}'
        inner = event_line(r,game.seed,stage)+round_cards(game,stage,r)
        if standalone:
            panel += f'<section class="print-round"><h3>{caption}</h3>{inner}</section>'
        else:
            panel += f'<details><summary>{caption}</summary>{inner}</details>'
    return panel + '</section>'


def document(game, css, demo=False):
    subtitle = "Пример партии" if demo else "Отчёт о партии"
    # В загружаемом отчёте используются шрифты устройства, все стили находятся внутри.
    return f"""<!doctype html><html lang="ru"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>СВЯЗАНО · {subtitle} {game.seed}</title><style>{css}</style></head>
    <body class="printable"><div class="wrap"><header><div class="brand">{LOGO}СВЯЗАНО</div>
    <strong>{subtitle}</strong></header>
    <main>{final(game, True)}
    <section class="analysis"><h2>Правила игры</h2>{instructions()}</section>
    <section class="analysis"><h2>Научная основа</h2>{sources()}</section></main>
    <footer>{NOTE}</footer></div></body></html>"""


def render(game, ticket, error=""):
    pages = {"home": home, "setup": setup, "brief": brief, "pass": between,
             "turn": turn, "reveal": between, "report": report, "final": final}
    return shell(pages[game.phase](game), game, ticket, error)

