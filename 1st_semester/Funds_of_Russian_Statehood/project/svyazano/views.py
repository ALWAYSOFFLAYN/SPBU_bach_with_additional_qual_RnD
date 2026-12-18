"""Русский интерфейс партии и автономный отчёт с раскрываемыми подробностями."""
from html import escape as esc

from content import ACTIONS, DOCUMENTS, EXCHANGE, FIELDS, GOALS, PLACES, RESEARCH, STATS
from program import (BLOCKS, BLOCK_STARTS, FORK, TOTAL, TOPICS, SCIENCE, MISSIONS,
                     PAPER_TOPICS, period, stage_name)
from engine import (TARGET, SIZE, RATE, PRIMARY_CAP, SECONDARY_CAP, REQUIRED_GAIN,
                    credits, current, outcome, compare, mission, tasks, surprise, support,
                    Move, simulate)
from dataclasses import replace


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
<path d="M9 33Q31 -20 55 31Q25 48 9 33Z" fill="none" stroke="#323136" stroke-width="4"/>
<circle cx="10" cy="31" r="9" fill="#723cbd"/><circle cx="32" cy="9" r="9" fill="#4d9a64"/>
<circle cx="54" cy="31" r="9" fill="#77767e"/></svg>"""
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



NOTE = "Результаты описывают учебный сценарий. По ним нельзя предсказывать карьеру или сравнивать качество образования в странах."
GOAL_TITLES = [g.title for g in GOALS]
STAT_ORDER = (0, 1, 2)


def more(label, body, title="", kind=""):
    """Родной details работает и в скачанном отчёте без скриптов."""
    text = f"<b>{title}</b>" if title else ""
    return (f'<details class="more {kind}"><summary title="{esc(label)}" aria-label="{esc(label)}">'
            f'{text}<span class="dots" aria-hidden="true">...</span></summary>'
            f'<div class="extra">{body}</div></details>')


def modal(key, label, body):
    return f"""<dialog id="{key}" aria-labelledby="heading-{key}"><div class="modal-top">
    <h2 id="heading-{key}">{label}</h2><button class="dismiss" type="button" data-close aria-label="Закрыть">{icon("close")}</button>
    </div><div class="modal-body">{body}</div></dialog>"""


def instructions():
    return """
    <div class="prose">
    <h3>Цель на троих</h3>
    <p>У каждого своя группа из 12 человек. Для общей победы в каждой группе хотя бы
    девять выпускников должны выйти на выбранный путь.</p>
    <h3>17 раундов</h3>
    <p>Два школьных этапа, восемь семестров бакалавриата и четыре магистратуры.
    Затем каждая группа уточняет свой выбор и проходит три этапа работы или науки.
    Накопленные ресурсы сохраняются. План можно поменять даже с работы на PhD.</p>
    <h3>Два решения за ход</h3>
    <p>Сначала обсудите условия. Потом по очереди выберите действие и адресата Нити, скрывая экран от остальных.
    Занятие даёт 2 знания, проект даёт 2 опыта, обмен даёт 2 связи. На карточке уже учтена поддержка.
    Нить добавляет другой группе 1 единицу того же ресурса за счёт игры. Две Нити складываются.</p>
    <p>Если две группы или все три выбрали «Обмен» в одном раунде,
    со следующего раунда каждый «Обмен» даёт ещё 1 знание до конца игры.</p>
    <h3>Перерыв</h3>
    <p>Откройте меню «…» и сохраните партию. В файл попадут все завершённые раунды.
    Чтобы продолжить, выберите «Загрузить партию» в меню на главном экране.
    Если прервать раунд, трое игроков сделают этот ход заново.</p>
    <h3>Общее событие</h3>
    <p>Когда все выбрали, откройте результат. Колода содержит по две карты на действие,
    с прибавкой или потерей 1 балла. Меняется только основной ресурс этого действия. Нити сохраняются.
    Все начисления можно раскрыть под кнопкой «…».</p>
    <h3>Как читать счёт</h3>
    <p>Каждые 6 баллов главного ресурса дают одно место на пути, максимум 5 мест.
    Второй ресурс даёт до 4 мест по тому же правилу.
    В каждом из трёх последних раундов нужно получить минимум 2 единицы указанного ресурса за этот ход.
    Учитываются помощь и событие. Выполненная задача даёт ещё одно место.</p>
    <p>Например, для работы в компании 24 опыта и 18 знаний дают 4 + 3 места. Две выполненные задачи
    доведут результат до 9. Каждые 6 баллов третьего ресурса помогают ещё одному оставшемуся
    выпускнику найти смежную работу. Остальные продолжают поиск.</p>
    <h3>Наука</h3>
    <p>У научной группы появляются тема работы, заявка на PhD, статья и защита.
    Выполнение всех трёх задач означает успешную защиту проекта группы в игре.
    Число выпускников на научном пути включает тех, кто продолжает исследования, и не равно числу полученных степеней.</p>
    </div>"""


def sources():
    def links(docs):
        return "".join(f'<li><a href="{esc(url)}" target="_blank" rel="noopener noreferrer">'
                       f'{esc(name)} {icon("export", 15)}</a><p>{esc(note)}</p></li>' for name,note,url in docs)
    return f"""<div class="prose"><p>{NOTE}</p>
    <p>Выбранная локация меняет подготовку при поступлении и три предложения поддержки.
    Для каждой локации выбран один пример. Календарь, баллы, действия и события условны.
    Продолжительность ступеней и порядок защиты в реальности могут различаться.</p>
    <h3>Образовательные программы</h3><ol>{links(DOCUMENTS)}</ol>
    <h3>Исследования и классификации</h3><ol>{links(RESEARCH)}</ol></div>"""


def shell(body, game, ticket, error=""):
    active = game.phase != "home"
    token = f'<input type="hidden" name="ticket" value="{ticket}">'
    cmd, label = ("home","В главное меню") if active else ("stop","Закрыть игру")
    question = "Прервать партию?" if active else "Закрыть игру?"
    note = ("Текущая партия завершится. Перед выходом можно сохранить завершённые раунды в меню."
            if active else "Чтобы сыграть снова, запустите программу.")
    confirm = modal("exit",question,f'<p>{note}</p><form action="/play" method="post" class="bar">{token}'
                    f'<button type="button" class="btn outline" data-close>Остаться</button>{btn(cmd,label)}</form>')
    guide = modal("help","Памятка игрока",f"""
        <div class="links"><a href="/assets/guide.png" target="_blank" rel="noopener">Увеличить {icon("export", 16)}</a>
        <a href="/assets/guide.png" download="Svyazano2-guide.png">Скачать PNG {icon("download",16)}</a></div>
        {more("Правила в текстовом виде", instructions(), "Правила текстом", "wide")}
        <img src="/assets/guide.png" alt="Правила игры. Текстовая версия доступна выше." class="poster" loading="lazy">""")
    code = f'<div class="sub">Код партии · {game.seed}</div>' if active else ""
    save_link = ""
    if not active:
        save_link = f"""<form method="post" action="/play" id="resume">{token}
            <input type="hidden" name="cmd" value="resume"><input type="hidden" name="saved">
            <input type="file" id="saved-file" accept=".json,application/json" hidden>
            <button type="button" class="btn text" id="choose-file">{icon("source")}Загрузить партию</button>
            <span id="file-error" role="alert"></span></form>"""
    elif game.phase != "setup":
        save_link = f"""<a class="btn text" href="/save" download>{icon("save")}Сохранить партию · {len(game.played)} / {TOTAL}</a>"""
        if game.pending:
            save_link += '<span class="sub">Сохраняются только завершённые раунды. Текущий ход потребуется повторить.</span>'
    menu = modal("menu","СВЯЗАНО 2.0",f"""{code}<div class="menu-list">
        {pop("help","Как играть","guide")}
        {save_link}
        {pop("refs","Научная основа","source")}
        <a class="btn text" href="/example" target="_blank" rel="noopener">{icon("export")}Пробный ход и пример партии</a>
        {pop("exit", label, "close")}</div><p class="sub">{NOTE}</p>""")
    err = f'<p role="alert" class="error">{esc(error)}</p>' if error else ""
    top = ""
    if game.phase not in ("home", "setup"):
        top = ("Демо · " if game.demo else "") + ("Финал" if game.phase == "final" else
               "Выбор пути" if game.phase == "fork" else f"Раунд {len(game.played)+1} / {TOTAL}")
    return f"""<!doctype html><html lang="ru"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta name="theme-color" content="#f5f5f7"><meta name="referrer" content="no-referrer">
    <title>СВЯЗАНО · 2.0</title><link rel="stylesheet" href="/assets/game.css">
    <script defer src="/assets/game.js"></script></head><body>
    <div class="wrap"><header><div class="brand">{LOGO}СВЯЗАНО</div>
    <div class="top-tools"><b>{top}</b><button type="button" class="dots" data-modal="menu"
    aria-label="Меню, правила и источники" title="Меню, правила и источники">...</button></div></header>
    <main>{err}<form method="post" action="/play" id="board" autocomplete="off">{token}{body}</form></main></div>
    {menu}{guide}{modal("refs","Научная основа",sources())}{confirm}</body></html>"""


def heading(upper, title):
    return f'<div class="heading"><div class="kicker">{upper}</div><h1>{title}</h1></div>'


def home(game):
    return f"""<section class="cover">
        <div class="pitch"><div class="kicker">Игра о выборе профессии</div>
        <h1>Связано</h1>
        <div class="meta"><span>{icon("people")}3 игрока</span><span>{icon("again")}17 раундов</span></div>
        <div class="bar">{btn("setup","Начать игру")}{pop("help","Как играть","guide","outline")}</div>
        <div class="demo-link">{btn("demo","Демо · 3 последних раунда","text","arrow")}</div></div>
        <img class="art" src="/assets/table.png" alt="Три студента обмениваются идеями за общим столом."></section>
        <div class="route"><span>Школа</span>{icon("arrow")}<span>Бакалавриат</span>{icon("arrow")}
        <span>Магистратура</span>{icon("arrow")}<span>Работа / PhD</span></div>"""


def badge(i, size=21):
    return f'<span class="badge t{i}">{icon(f"team{i}",size)}</span>'


def nameplate(i, g):
    return f"""<div class="plate">{badge(i)}<div><h3>{esc(g.name)}</h3>
    <p>{PLACES[g.place]} · {FIELDS[g.field].title}</p></div></div>"""


def drop(label, key, values, selected, attrs=""):
    options = "".join(f'<option value="{i}"{" selected" if i == selected else ""}>{esc(v)}</option>'
                      for i,v in enumerate(values))
    return f'<label class="control">{label}<select name="{key}" {attrs}>{options}</select></label>'


def chip(k, value):
    return f'<span class="chip s{k}">{icon(k,16)}{STATS[k]} <b>{value}</b></span>'


def stats_line(values):
    return '<div class="chips">' + "".join(chip(k,values[k]) for k in STAT_ORDER) + '</div>'


def goal_options(selected, field=None):
    rows = []
    for k, goal in enumerate(GOALS):
        desc = goal.note
        if field is not None:
            desc += " " + ("Тема работы — «"+PAPER_TOPICS[field]+"»." if k == SCIENCE else
                           "Пример — "+FIELDS[field].jobs[k].lower()+".")
        rows.append(f"""<div class="goal-info" data-goal="{k}"{"" if selected==k else " hidden"}>
            <div class="chips">{chip(goal.primary,30)}{chip(goal.secondary,24)}</div>
            {more("Описание цели",f'<p>{desc}</p><p>Показаны целевые значения двух ресурсов. Каждые 6 баллов дают одно место. Сверх цели баллы сохраняются на случай смены пути.</p>')}</div>""")
    return "".join(rows)


def setup(game):
    cards = []
    for i, g in enumerate(game.groups):
        cards.append(f"""<section class="panel t{i} config">
            <div class="player-title">{badge(i)}Игрок {i+1}</div>
            <label class="control">Группа<input name="name{i}" maxlength="18" required value="{esc(g.name)}"></label>
            {drop("Локация",f"place{i}",PLACES,g.place)}
            {drop("Направление",f"field{i}",[f.title for f in FIELDS],g.field)}
            {drop("План после учёбы",f"goal{i}",GOAL_TITLES,g.goal,"data-target")}
            {goal_options(g.goal)}</section>""")
    key = f"""<div class="seed"><label for="seed">Код партии</label>
        <input id="seed" name="seed" type="text" inputmode="numeric" pattern="[0-9]{{1,8}}" value="{game.seed}" maxlength="8" required>
        <button type="button" class="btn outline" id="shuffle">{icon("again",17)} Сменить</button></div>
        <p>При одинаковом коде повторятся случайные события. Группы могут выбрать одну локацию.
        Стартовый план можно поменять после магистратуры.</p>"""
    return heading("Цель · 9 из 12 в каждой группе","Соберите группы") + f"""
        <div class="cols">{"".join(cards)}</div>{more("Код партии и правила настройки",key,"Код партии","wide")}
        <div class="bar end">{btn("start","К первому раунду")}</div>"""


def track(r):
    pieces = []
    for (title, count), start in zip(BLOCKS, BLOCK_STARTS):
        ticks = "".join('<i class="' + ("past" if k < r else "now" if k == r else "") + '"></i>'
                        for k in range(start, start + count))
        tone = "active" if start <= r < start + count else ""
        pieces.append(f'<div class="{tone}"><b>{title}</b><div>{ticks}</div></div>')
    return '<div class="track" aria-hidden="true">' + "".join(pieces) + '</div>'


def delta(row):
    return tuple(a - b for a,b in zip(row.after.stats, row.before.stats))


def gain_line(row):
    return '<div class="chips">' + "".join(chip(k, f"{v:+d}") for k,v in enumerate(delta(row)) if v) + '</div>'


def audit(game, hist, r):
    stage, rows = hist[r], []
    event = surprise(r, game.seed)
    for i, g in enumerate(game.groups):
        row = stage.rows[i]
        a = row.move.action
        ledger = "".join(f'<li>{esc(e.reason)} <b>{STATS[e.stat]} {e.amount:+d}</b></li>' for e in row.entries)
        m = mission(g, r)
        result = ""
        if m:
            label = m.done if row.after.milestones[-1] else m.waiting
            result = f'<p><b>{label}.</b> {STATS[m.focus]} {delta(row)[m.focus]:+d} за ход при цели +{REQUIRED_GAIN}.</p>'
        _, offer = support(g, i, r, game.seed)
        info = f'<p>{offer.title}. {offer.story} Бонус для действия «{ACTIONS[offer.action]}» равен +{offer.amount}.</p>'
        rows.append(f"""<section class="log-row"><h3>{esc(g.name)}</h3>
            <p>{tasks(g,r)[a]} · Нить → {esc(game.groups[row.move.to].name)}</p>
            <ul class="ledger">{ledger}</ul>{result}
            {stats_line(row.after.stats)}{info}</section>""")
    club = ("С этого момента открыт Клуб обмена." if stage.club_open and not stage.club_before
            else "Клуб обмена уже открыт." if stage.club_open else "Клуб обмена закрыт.")
    return f"""<p><b>{event.text}.</b> {ACTIONS[event.action]} · {STATS[event.action]} {event.change:+d}. {club}</p>
        <div class="cols audit">{"".join(rows)}</div>"""


def last_result(game, hist):
    if not hist:
        return ""
    r = len(hist) - 1
    event, stage = surprise(r,game.seed), hist[r]
    club = '<strong class="ok">Клуб открыт</strong>' if stage.club_open and not stage.club_before else ""
    lines = []
    for i, row in enumerate(stage.rows):
        m = mission(game.groups[i], r)
        result = ""
        if m:
            ok = row.after.milestones[-1]
            result = f'<small class="{"ok" if ok else "sub"}">{m.done if ok else m.waiting}</small>'
        lines.append(f'<div><b>{esc(game.groups[i].name)}</b>{gain_line(row)}{result}</div>')
    label = (f'Итог раунда {r+1} <span class="event-label">{icon("event",16)} '
             f'{ACTIONS[event.action]} {event.change:+d}</span> {club}')
    return more("Изменения за прошлый раунд и расчёт баллов",
                f'<div class="cols gains">{"".join(lines)}</div>'+audit(game,hist,r),label,"wide last")


def target_bars(g, score):
    goal = GOALS[g.goal]
    bars = []
    for k, limit in ((goal.primary,PRIMARY_CAP*RATE), (goal.secondary,SECONDARY_CAP*RATE)):
        n = score.stats[k]
        text = f'{n} / {limit}' if n < limit else f'{n} {icon("check",16)}'
        bars.append(f"""<div class="meter s{k}"><span>{icon(k,16)} {STATS[k]}</span>
        <b title="Цель · {limit}">{text}</b><progress value="{min(n,limit)}" max="{limit}" aria-label="{STATS[k]}"></progress></div>""")
    other = 3 - goal.primary - goal.secondary
    return '<div class="meters">' + "".join(bars) + chip(other, score.stats[other]) + '</div>'


def mission_hint(g, r):
    m = mission(g,r)
    if not m:
        return ""
    return f'<div class="mission"><b>{m.title}</b><span>За ход {chip(m.focus,"+2")}</span></div>'


def context(g, i, r, seed, club, score):
    layer, offer = support(g, i, r, seed)
    goal = GOALS[g.goal]
    story = f'<p><b>{offer.title}.</b> {offer.story} Действие «{ACTIONS[offer.action]}» получает +{offer.amount}.</p>'
    if layer in ("prep","public"):
        label, note, link = DOCUMENTS[g.place]
        story += (f'<p><a href="{esc(link)}" target="_blank" rel="noopener noreferrer">{label} {icon("export",14)}</a>. '
                  f'{note} Размер бонуса условный.</p>')
    if club:
        story += '<p>Клуб открыт. «Обмен» дополнительно даёт 1 знание.</p>'
    story += (f'<p><b>{goal.title}.</b> {goal.note} Каждые 6 баллов дают одно место, до пяти за первый ресурс '
              'и до четырёх за второй. Третий ресурс помогает выйти на смежную работу.</p>')
    if r >= FORK:
        if g.goal == SCIENCE:
            story += f'<p>Тема работы группы — «{PAPER_TOPICS[g.field]}».</p>'
        else:
            story += f'<p>Пример для вашего направления — {FIELDS[g.field].jobs[g.goal].lower()}.</p>'
        story += ('<p>Для выполнения задачи нужен прирост указанного ресурса минимум на 2 за текущий раунд. '
                  'Нити от других игроков и событие учитываются. Отдельная задача даёт одно место на пути.</p>')
        story += stamps(g, score)
    return story


def brief(game):
    hist = game.history()
    r = len(hist)
    top = stage_name(r) if r >= 2 else "Школа · этап " + str(r+1) + " из 2"
    cards = []
    club = hist and hist[-1].club_open
    for i, g in enumerate(game.groups):
        score = current(hist, i)
        _, offer = support(g, i, r, game.seed)
        offer_label = f'{offer.title} <span class="boost">{ACTIONS[offer.action]} +{offer.amount}</span>'
        cards.append(f"""<section class="panel t{i}">{nameplate(i,g)}
            <div class="plan">{GOAL_TITLES[g.goal]}</div>
            {target_bars(g,score)}{mission_hint(g,r)}
            {more("Условия и цель группы",context(g,i,r,game.seed,club,score),offer_label,"offer")}</section>""")
    back = (btn("adjust","Изменить группы","outline","back") if r == 0 else
            btn("refork","Изменить путь","outline","back") if r == FORK else "")
    return f"""{track(r)}{heading(top,TOPICS[r])}
        <div class="cols">{"".join(cards)}</div>{last_result(game,hist)}
        <div class="bar end">{back}{btn("turn","Первый ход · "+esc(game.groups[0].name))}</div>"""


def fork(game):
    hist = game.history()
    cards = []
    for i, g in enumerate(game.groups):
        options = "".join(f'<option value="{k}"{" selected" if g.goal==k else ""}>{goal.title}</option>'
                          for k,goal in enumerate(GOALS) if k != SCIENCE)
        cards.append(f"""<section class="panel t{i} fork">{nameplate(i,g)}
            {stats_line(current(hist,i).stats)}
            <div class="tabs">
            <label><input type="radio" name="branch{i}" value="job" {"checked" if g.goal!=SCIENCE else ""}><span>Работа</span></label>
            <label><input type="radio" name="branch{i}" value="phd" {"checked" if g.goal==SCIENCE else ""}><span>Наука · PhD</span></label>
            </div><div class="work" {"" if g.goal!=SCIENCE else "hidden"}>
            <label class="control">Профессия<select data-work>{options}</select></label></div>
            <div class="paper" {"" if g.goal==SCIENCE else "hidden"}><b>Тема исследования</b>{PAPER_TOPICS[g.field]}</div>
            <input type="hidden" name="path{i}" value="{g.goal}" data-path data-science="{SCIENCE}">
            {goal_options(g.goal,g.field)}</section>""")
    return f"""{track(FORK)}{heading("Магистратура завершена","Работа или наука?")}
        <div class="cols">{"".join(cards)}</div>{last_result(game,hist)}
        <div class="bar end">{btn("paths","Подтвердить пути")}</div>"""


def between(game):
    i = len(game.pending)
    reveal = i == 3
    emblem = icon("people", 46) if reveal else badge(i, 42)
    title = "Все сделали выбор" if reveal else esc(game.groups[i].name)
    label = "Общий экран" if reveal else "Передайте устройство · игрок " + str(i+1)
    action = btn("reveal", "Открыть итог раунда",symbol="event") if reveal else btn("turn","Открыть ход")
    return f"""{track(len(game.played))}<section class="between"><div>{emblem}</div>
        {heading(label,title)}{action}</section>"""


def turn(game, training=False):
    i, r = len(game.pending), len(game.played)
    g = game.groups[i]
    hist = game.history()
    score, club = current(hist,i), bool(hist and hist[-1].club_open)
    _, offer = support(g,i,r,game.seed)
    moves, recipients = [], []
    for a, label in enumerate(tasks(g,r)):
        gain = 2 + (offer.amount if offer.action == a else 0)
        extra = chip(0,"+1") if club and a == EXCHANGE else ""
        moves.append(f"""<label class="move s{a}">
          <input type="radio" required name="action" value="{a}" data-stat="{STATS[a]}">
          <span class="tile"><span class="move-name">{icon(a,22)} {ACTIONS[a]}<i></i></span>
          <strong>{label}</strong><span class="chips">{chip(a,"+"+str(gain))}{extra}</span></span></label>""")
    for j, other in enumerate(game.groups):
        if i == j:
            continue
        need = mission(other,r)
        priority = (f'<span class="sub">Цель · {STATS[need.focus].lower()}</span>' if need else
                    f'<span class="sub">{GOAL_TITLES[other.goal]}</span>')
        recipients.append(f"""<label class="recipient t{j}"><input type="radio" required name="to" value="{j}">
            <span class="tile">{badge(j)}<b>{esc(other.name)}</b>{priority}<i></i></span></label>""")
    help_text = (context(g,i,r,game.seed,club,score) +
                 '<p>Бонусы уже учтены на карточках. Общее событие может изменить сумму на один балл в любую сторону.</p>')
    thread = ("<p>Нить передаёт другой группе +1 к основному ресурсу выбранного действия. "
              "Ваши баллы остаются у вас. Две Нити складываются. Если две или три группы выберут «Обмен», "
              "откроется Клуб. Со следующего раунда каждый «Обмен» добавит 1 знание.</p>")
    action = "" if training else '<div class="bar end">' + btn("move","Подтвердить ход",symbol="check") + '</div>'
    return f"""<div class="playing"><div class="turnhead"><div>
        <div class="kicker">{stage_name(r)} · игрок {i+1} из 3</div>
        <h1>{esc(g.name)}</h1><div class="sub">{FIELDS[g.field].title} · {GOAL_TITLES[g.goal]}</div>
        </div>{target_bars(g,score)}</div>{mission_hint(g,r)}
        {more("Бонусы, задача и правила подсчёта",help_text, "1. Выберите действие","prompt")}
        <div class="cols choices">{"".join(moves)}</div>
        {more("Как работает Нить",thread,'2. Кому отправить Нить? <span id="gift" aria-live="polite"></span>',"prompt")}
        <div class="duo">{"".join(recipients)}</div>
        {action}</div>"""


def stamps(g, score):
    items = []
    for j,m in enumerate(MISSIONS[g.goal]):
        if j < len(score.milestones):
            ok = score.milestones[j]
            word = (m.done if ok else m.waiting)
            mark = "✓" if ok else "–"
        else:
            mark, word = "·", f"{STATS[m.focus]} +{REQUIRED_GAIN}"
        items.append(f'<li><b>{mark} {m.title}</b><span>{word}</span></li>')
    return '<ul class="stamps">' + "".join(items) + '</ul>'


def outcome_card(game, hist, i):
    g = game.groups[i]
    score = current(hist,i)
    goal = GOALS[g.goal]
    result = outcome(g,score)
    yes, side, wait = result
    a,b,c = credits(g,score)
    reached = yes >= TARGET
    status = "Цель достигнута" if reached else f"До цели · {TARGET-yes}"
    badge_class = "ok" if reached else "sub"
    line = FIELDS[g.field].jobs[g.goal]
    if g.goal == SCIENCE:
        line = "Защита PhD состоялась" if c == 3 else "Исследование продолжается"
    dots = "".join(f'<i class="{kind}"></i>'*count for kind,count in zip(("chosen","side","pending"),result))
    job = f'<p>Пример работы по направлению — {line.lower()}.</p>'
    if g.goal == SCIENCE:
        job = (f'<p><b>Тема работы</b> — «{PAPER_TOPICS[g.field]}». {line}. '
               'Три выполненные задачи означают защиту проекта группы. Число участников научного пути '
               'включает тех, кто ещё работает над исследованием.</p>')
    first, second = goal.primary, goal.secondary
    third = 3 - first - second
    initial = game.initial[i].goal
    plan = f'<p>Первоначальный план — {GOAL_TITLES[initial].lower()}.</p>' if initial != g.goal else ""
    breakdown = f"""{plan}{job}{stamps(g, score)}
        <p><b>На выбранном пути · {a} + {b} + {c} = {yes}</b></p>
        <ul class="ledger"><li>{STATS[first]} · {score.stats[first]} <b>{a} из {PRIMARY_CAP}</b></li>
        <li>{STATS[second]} · {score.stats[second]} <b>{b} из {SECONDARY_CAP}</b></li>
        <li>Задачи <b>{c} из 3</b></li></ul>
        <p>Каждые {RATE} баллов дают одно место до указанного предела.
        На смежную занятость влияет третий ресурс «{STATS[third]}». Накоплено баллов — {score.stats[third]}.
        Таких выпускников в этой группе — {side}. Продолжают поиск — {wait}.</p>"""
    return f"""<section class="panel t{i} graduate">{nameplate(i,g)}
        <div class="plan">{goal.title}</div>
        <div class="out-count"><strong>{yes}<small> / {SIZE}</small></strong><b class="{badge_class}">{status}</b></div>
        <div class="dotplot" aria-hidden="true">{dots}</div>
        <div class="legend"><span>На пути <b>{yes}</b></span><span>Смежно <b>{side}</b></span><span>Поиск <b>{wait}</b></span></div>
        <div class="result-title">{line}</div>{more("Как сложился результат",breakdown,f"Задачи · {c} из 3","offer")}</section>"""


def table(groups, rows, first, signed=False):
    names = "".join(f'<th scope="col">{esc(g.name)}</th>' for g in groups)
    cells = []
    for label, totals in rows:
        counts = "".join(f'<td>{x:+d}</td>' if signed and x else f"<td>{x}</td>" for x in totals)
        cells.append(f'<tr><th scope="row">{label}</th>{counts}</tr>')
    return f"""<div class="table-wrap"><table><thead><tr><th scope="col">{first}</th>{names}</tr></thead>
    <tbody>{"".join(cells)}</tbody></table></div>"""


def analysis_panels(game,hist):
    changes, places = compare(game.groups,game.seed,game.played)
    actual = tuple(outcome(g,current(hist,i)).on_goal for i,g in enumerate(game.groups))
    factors = f"""<p>В каждой строке игра отключила один фактор, сохранив ваши решения.
        Число показывает разницу между исходным результатом и результатом без этого фактора.
        Например, +1 означает, что с ним на выбранном пути оказался ещё один человек.</p>
        {table(game.groups,changes,"Фактор",True)}
        <p>Каждый вариант рассчитан отдельно. Эффекты пересекаются, поэтому их нельзя складывать.
        Ноль возможен и при изменении баллов, если новый порог не пройден.</p>"""
    locations = f"""<p>Строка показывает, сколько человек в каждой группе вышли бы на выбранный путь при других
        условиях поступления и поддержки. Направления, решения, Нити и код партии сохранены.</p>
        {table(game.groups,[("Ваша партия",actual),*zip(PLACES,places)],"Локация")}
        <p>Для локации выбран один пример программы. {NOTE}</p>"""
    story = "".join(more(f"Разбор раунда {r+1}",audit(game,hist,r),f"{r+1:02d} · {stage_name(r)}","wide")
                    for r in range(len(hist)))
    return (more("Оценить влияние отдельных факторов",factors,"Что повлияло на результат","wide") +
            more("Пересчитать те же решения с другими программами",locations,"Если сменить локацию","wide") +
            more("Открыть решения, начисления и события",story,f"Журнал · {len(hist)} раундов","wide"))


def final(game, standalone=False):
    hist = game.history()
    results = [outcome(g,current(hist,i)).on_goal for i,g in enumerate(game.groups)]
    title = "Общая победа" if min(results) >= TARGET else "Итоги выпуска"
    count = sum(x >= TARGET for x in results)
    top = heading(f"Цель 9 из 12 · справились {count} из 3 групп",title)
    cards = "".join(outcome_card(game,hist,i) for i in range(3))
    total = f'<div class="total"><b>{sum(results)} из {SIZE*3}</b>на выбранном пути</div>'
    actions = ""
    if not standalone:
        actions = f"""<div class="bar final-actions">
            <a class="btn primary" href="/report" download>Скачать отчёт {icon("download")}</a>
            {btn("from_fork","Переиграть с выбора пути","outline","again")}
            {btn("again","С первого раунда","text","again")}
            {btn("edit","Изменить группы","text","people")}</div>"""
    return f"""<div class="finish-head">{top}{total}</div><div class="cols">{cards}</div>
        {last_result(game,hist)}{analysis_panels(game,hist)}{actions}"""


def try_science(game):
    """Шесть вариантов одного хода, заранее рассчитанных движком партии."""
    i, r = 1, FORK + 1
    g = game.groups[i]
    m = mission(g,r)
    sample = replace(game,phase="turn",played=game.played[:r],pending=game.played[r][:i])
    options = []
    for a in range(3):
        for j in (0,2):
            batch = list(game.played[r])
            batch[i] = Move(a,j)
            moves = sample.played + (tuple(batch),)
            hist = simulate(game.groups,game.seed,moves)
            row = hist[r].rows[i]
            earned = delta(row)[m.focus]
            ok = row.after.milestones[-1]
            name = esc(game.groups[j].name)
            summary = m.done if ok else m.waiting
            info = f"""<p>Для статьи нужно получить за ход хотя бы +2 к опыту. Два других игрока уже
                выбрали действия. Ниже видно, как ваш выбор изменил общий результат раунда.
                При смене карточки расчёт обновится.</p>{audit(game,hist,r)}"""
            options.append(f"""<div class="scenario a{a}t{j}" role="status">
                <div class="try-result"><h3>{summary}</h3>
                <div class="chips">{chip(m.focus,f"{earned:+d}")} <b>Нить → {name}</b> {chip(a,"+1")}</div></div>
                {more("Посмотреть начисления", info, "Как получился результат", "wide")}</div>""")
    return f"""<div class="try">{turn(sample,True)}
        <div class="try-bottom">{"".join(options)}</div></div>
        {more("Посмотреть полный пример без изменений",final(game,standalone=True),
              "Исходная партия · итоги 17 раундов","wide")}"""


def document(game, css, demo=False):
    label = "Пробный ход · раунд 16" if demo else "Деморежим" if game.demo else "Итоги партии"
    if game.demo:
        label += " · первые 14 раундов заданы"
    return f"""<!doctype html><html lang="ru"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1"><meta name="referrer" content="no-referrer">
    <title>СВЯЗАНО 2.0 · {label} · {game.seed}</title><style>{css}</style></head>
    <body><div class="wrap report"><header><div class="brand">{LOGO}СВЯЗАНО</div>
    <b>{label} · код {game.seed}</b></header>
    <main>{try_science(game) if demo else final(game,standalone=True)}
    {more("Открыть правила и формулы",instructions(),"Правила и расчёт","wide")}
    {more("Открыть пояснения и ссылки",sources(),"Научная основа и ограничения","wide")}
    <footer>Основы российской государственности · учебная модель · версия 2.0</footer></main>
    </div></body></html>"""


def render(game,ticket,error=""):
    view = {"home": home, "setup": setup, "brief": brief, "fork": fork,
            "pass": between, "turn": turn, "reveal": between, "final": final}[game.phase]
    return shell(view(game),game,ticket,error)

