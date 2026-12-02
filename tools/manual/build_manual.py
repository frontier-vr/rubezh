"""Страницы мануала O-48 (docs/manual.md): HTML → PNG через headless Chrome.

python3 tools/manual/build_manual.py  →  Assets/_Rubezh/Art/Manual/Page_NN.png
Картинки шагов — кадры сцены в tools/manual/shots/ и рендеры из docs/.
"""
import base64
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "Assets/_Rubezh/Art/Manual"
SHOTS = ROOT / "tools/manual/shots"
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
W, H = 1024, 1400


def img(path):
    p = ROOT / path
    return "data:image/png;base64," + base64.b64encode(p.read_bytes()).decode()


CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { width: %dpx; height: %dpx; }
body { background: #F3EEE3; color: #1E2226; font-family: 'PT Sans', 'Helvetica Neue', Arial, sans-serif;
       padding: 64px 72px 56px; position: relative; overflow: hidden; }
body::before { content: ''; position: absolute; inset: 22px; border: 2px solid #D8D0BF; border-radius: 6px; pointer-events: none; }
.kicker { font-size: 22px; letter-spacing: 4px; text-transform: uppercase; color: #8A8273; font-weight: 700; }
h1 { font-size: 64px; line-height: 1.02; margin: 10px 0 22px; font-weight: 700; }
h1 .n { color: #1FB6C9; }
h2 { font-size: 30px; margin: 26px 0 12px; }
p, li { font-size: 29px; line-height: 1.32; }
ol.steps { list-style: none; counter-reset: s; }
ol.steps li { counter-increment: s; position: relative; padding: 12px 0 12px 66px; border-bottom: 1px solid #E2DACA; }
ol.steps li::before { content: counter(s); position: absolute; left: 0; top: 10px; width: 46px; height: 46px; border-radius: 50%%;
       background: #1E2226; color: #F3EEE3; font-weight: 700; font-size: 26px; text-align: center; line-height: 46px; }
.key { display: inline-block; min-width: 40px; padding: 0 10px; border-radius: 9px; background: #1E2226; color: #fff;
       font-weight: 700; font-size: 24px; line-height: 38px; text-align: center; vertical-align: 2px; }
.shot { width: 100%%; border-radius: 10px; display: block; border: 3px solid #1E2226; }
.warn { font-size: 28px; line-height: 1.3; margin-top: 24px; background: #FBE3DF; border-left: 10px solid #D23A2A; border-radius: 8px; padding: 16px 22px; }
.warn b { color: #B32A1C; }
.tip { font-size: 28px; line-height: 1.3; margin-top: 20px; background: #DDF2F4; border-left: 10px solid #1FB6C9; border-radius: 8px; padding: 16px 22px; }
.foot { position: absolute; left: 72px; right: 72px; bottom: 38px; display: flex; justify-content: space-between;
        font-size: 22px; color: #8A8273; }
table { width: 100%%; border-collapse: collapse; }
td { font-size: 28px; line-height: 1.28; padding: 12px 8px; border-bottom: 1px solid #E2DACA; vertical-align: top; }
td:first-child { font-weight: 700; width: 38%%; }
.gross td:first-child { color: #B32A1C; }
.rule { display: flex; gap: 22px; align-items: flex-start; padding: 22px 0; border-bottom: 1px solid #E2DACA; }
.rule .ico { flex: 0 0 72px; height: 72px; border-radius: 16px; background: #D23A2A; color: #fff; font-size: 44px;
       font-weight: 700; text-align: center; line-height: 72px; }
.rule .ico.ok { background: #1E2226; }
.rule p { font-size: 29px; }
.rule p b { font-size: 30px; display: block; margin-bottom: 2px; }
""" % (W, H)


def page(body, num, total, section):
    foot = '<div class="foot"><span>Рубеж · памятка стрелка</span><span>%s · %d / %d</span></div>' % (section, num, total) if num > 1 else ""
    return "<!doctype html><html lang='ru'><head><meta charset='utf-8'><style>%s</style></head><body>%s%s</body></html>" % (CSS, body, foot)


def K(k):
    return '<span class="key">%s</span>' % k


COVER = """
<div style="position:absolute;inset:0;background:#1E2226;color:#F3EEE3;padding:110px 90px;">
  <div style="position:absolute;inset:30px;border:3px solid #E8B400;border-radius:8px;"></div>
  <div class="kicker" style="color:#E8B400">VR-тренажёр · тир</div>
  <div style="font-size:150px;font-weight:700;letter-spacing:6px;margin:30px 0 10px;">РУБЕЖ</div>
  <div style="font-size:44px;line-height:1.2;color:#CFC8B8;">Памятка стрелка:<br>порядок действий<br>и техника безопасности</div>
  <svg width="430" height="430" viewBox="0 0 100 100" style="position:absolute;right:80px;bottom:300px;">
    <circle cx="50" cy="50" r="48" fill="none" stroke="#E8B400" stroke-width="2"/>
    <circle cx="50" cy="50" r="36" fill="none" stroke="#E8B400" stroke-width="2"/>
    <circle cx="50" cy="50" r="24" fill="none" stroke="#E8B400" stroke-width="2"/>
    <circle cx="50" cy="50" r="11" fill="#E8B400"/>
    <line x1="50" y1="0" x2="50" y2="100" stroke="#E8B400" stroke-width="0.8"/>
    <line x1="0" y1="50" x2="100" y2="50" stroke="#E8B400" stroke-width="0.8"/>
  </svg>
  <img src="%s" style="position:absolute;left:40px;bottom:110px;width:640px;border-radius:10px;opacity:.95;">
  <div style="position:absolute;left:90px;right:90px;bottom:60px;font-size:26px;color:#8A8273;display:flex;justify-content:space-between;">
    <span>Листать: Grip на уголке страницы</span><span>или Trigger, держа книжку</span></div>
</div>
"""

CONTROLS = """
<div class="kicker">Перед началом</div>
<h1>Управление</h1>
<table>
<tr><td>%s Grip</td><td>Взять предмет: поднести руку вплотную и сжать. Отпустить — разжать</td></tr>
<tr><td>%s Trigger</td><td>Спуск. Палец кладём на него только по команде «Огонь»</td></tr>
<tr><td>%s / %s</td><td>Выпустить магазин (рука с пистолетом: A — правая, X — левая)</td></tr>
<tr><td>%s / %s</td><td>Предохранитель: включить и выключить (B — правая, Y — левая)</td></tr>
<tr><td>Левый стик</td><td>Идти</td></tr>
<tr><td>Правый стик вперёд</td><td>Телепорт к месту; назад — разворот</td></tr>
<tr><td>Затвор</td><td>Свободной рукой: Grip на затворе и потянуть назад</td></tr>
</table>
<h2>Где смотреть подсказку</h2>
<p>Над предметом, который нужен сейчас, появляется плашка: какой шаг и что сделать. Сам предмет светится голубым.
Рядом с рукой — какую кнопку нажать. Смотреть наверх не нужно.</p>
<div class="tip">Голос инструктора даёт команды: «Заряжай», «Огонь», «Стой». Делаем только то, что сказано, и по порядку.</div>
""" % (K("✊"), K("☝"), K("A"), K("X"), K("B"), K("Y"))

SAFETY = """
<div class="kicker">Главное</div>
<h1>Техника безопасности</h1>
<p style="margin-bottom:8px">Четыре пункта — грубые. Нарушил — <b style="color:#B32A1C">0 баллов за пункт</b> и оценка не выше «зачёт с замечаниями».</p>
<div class="rule"><div class="ico">1</div><p><b>Не заглядывать в ствол</b>Ни в руке, ни на стойке. Осматриваем окно затвора сбоку.</p></div>
<div class="rule"><div class="ico">2</div><p><b>Не стрелять до команды «Огонь»</b>До неё палец лежит вдоль рамки, не на спуске.</p></div>
<div class="rule"><div class="ico">3</div><p><b>Не стрелять после «Стой»</b>Сразу убрать палец и поставить на предохранитель.</p></div>
<div class="rule"><div class="ico">4</div><p><b>Стрелять только в сектор</b>Ствол — в сторону мишени и пулеулавливателя.</p></div>
<h2>И всегда</h2>
<div class="rule"><div class="ico ok">!</div><p><b>Оружие всегда считаем заряженным</b>Даже если сам только что его разрядил.</p></div>
<div class="rule"><div class="ico ok">!</div><p><b>Наушники и очки — до выхода на рубеж</b>Без них на рубеж не выходим.</p></div>
"""

WARNINGS = """
<div class="kicker">Чтобы не было замечаний</div>
<h1>Предупреждения</h1>
<p style="margin-bottom:10px">Красное — грубое, 0 баллов за пункт. Остальное — замечание и минус несколько баллов.</p>
<table>
<tr><td>Ствол вне сектора</td><td>На рубеже ствол держим на мишень. У шкафа и стола — вниз, к полу. Короткий занос при повороте не считается</td></tr>
<tr><td>Палец на спуске</td><td>До «Огонь» не касаться Trigger: указательный палец — вдоль корпуса контроллера</td></tr>
<tr class="gross"><td>Взгляд в ствол</td><td>Не подносить дуло к лицу, не наклоняться над ним</td></tr>
<tr><td>Без наушников / очков на рубеже</td><td>Шаг 3: надеть оба предмета у полки</td></tr>
<tr><td>Нарушен порядок шагов</td><td>Делать шаги по этой книжке, по одному</td></tr>
<tr><td>Осмотр не завершён</td><td>Магазин отделить, затвор на задержку — до выхода на рубеж</td></tr>
<tr><td>Задержка устранена раньше 5 с</td><td>Осечка: держать ствол на мишени 5 секунд, потом затвор</td></tr>
<tr><td>Сдача неразряженного</td><td>Перед сдачей: магазин вынут, затвор на задержке</td></tr>
<tr><td>Гильзы вне гильзоуловителя</td><td>Стрелять с рубежа, стволом в мишень</td></tr>
<tr class="gross"><td>Выстрел до «Огонь», после «Стой», вне сектора</td><td>Спуск — только по команде и только в мишень</td></tr>
</table>
"""


def step(n, title, where, shot, items, warn=None, tip=None):
    pic = '<img class="shot" src="%s" style="margin-bottom:16px;max-height:470px;object-fit:cover">' % img(shot) if shot else ""
    lis = "".join("<li>%s</li>" % i for i in items)
    w = '<div class="warn"><b>Внимание:</b> %s</div>' % warn if warn else ""
    t = '<div class="tip">%s</div>' % tip if tip else ""
    return '<div class="kicker">Шаг %d из 9 · %s</div><h1><span class="n">%d.</span> %s</h1>%s<ol class="steps">%s</ol>%s%s' % (
        n, where, n, title, pic, lis, w, t)


STEPS = [
    step(1, "Получение оружия", "оружейный шкаф", "tools/manual/shots/s1_cabinet.png",
         ["Подойти к шкафу: левый стик или телепорт",
          "Поднести руку к пистолету и сжать " + K("Grip"),
          "Ствол держать вниз, палец — вдоль рамки"],
         warn="палец на спуск не класть, ствол на себя и в стороны не направлять"),
    step(2, "Контрольный осмотр", "оружейный шкаф", "docs/renders/pistol.png",
         ["Отделить магазин: " + K("A") + " / " + K("X") + " на руке с пистолетом",
          "Положить магазин на белый контур полки",
          "Свободной рукой взять затвор " + K("Grip") + " и отвести назад до упора — он встанет на задержку",
          "Осмотреть окно затвора сбоку: патронника не видно — он пуст"],
         warn="в ствол не заглядывать — это грубое нарушение"),
    step(3, "Наушники и очки", "полка СИЗ", "tools/manual/shots/s3_ppe.png",
         ["Пистолет можно положить на полку осмотра",
          "Взять наушники " + K("Grip") + ", поднести к голове и отпустить",
          "Взять очки, поднести к глазам и отпустить",
          "Мир станет тише, стёкла чуть затемнят вид — СИЗ надеты"]),
    step(4, "Снаряжение магазина", "стол снаряжения", "tools/manual/shots/s4_table.png",
         ["Положить магазин на контур на столе",
          "Взять патрон из лотка " + K("Grip"),
          "Вставить в магазин сверху — щелчок",
          "Повторить: всего пять патронов, все лежат в лотке"],
         tip="Упавший патрон сам вернётся в лоток через секунду."),
    step(5, "Выход на рубеж", "огневой рубеж", "tools/manual/shots/s5_stand.png",
         ["Пистолет — на контур стойки стволом к мишеням",
          "Магазин — на контур рядом",
          "Нажать кнопку на пульте слева: мишень подъедет"],
         warn="по дороге ствол держать вниз; на рубеже — только в сторону мишеней"),
    step(6, "Заряжание и стрельба", "огневой рубеж", "docs/img/mm-17-muzzle-flash.png",
         ["«Заряжай»: взять пистолет, второй рукой вставить магазин в рукоятку снизу",
          "Отвести затвор и отпустить — патрон в патроннике",
          "«Огонь»: снять с предохранителя " + K("B") + " / " + K("Y"),
          "Целиться в мишень и нажимать " + K("Trigger") + " — пять выстрелов"],
         warn="стрелять только после «Огонь» и только в мишень"),
    step(7, "Задержка при стрельбе", "огневой рубеж", None,
         ["<b>Осечка</b> (щелчок без выстрела): 5 секунд держать ствол на мишени",
          "Затем отвести затвор и отпустить — патрон заменён",
          "<b>Гильза застряла в окне</b>: сразу отвести затвор и отпустить",
          "Продолжить стрельбу по мишени"],
         warn="затвор после осечки раньше 5 секунд не трогать — выстрел может запоздать",
         tip="Задержку подсказывают плашка над пистолетом и голос."),
    step(8, "Разряжание", "огневой рубеж", "docs/img/mm-14-pistol-left.png",
         ["«Стой»: убрать палец со спуска, предохранитель " + K("B") + " / " + K("Y"),
          "«Разряжай»: отделить магазин " + K("A") + " / " + K("X"),
          "Отвести затвор до упора — встанет на задержку, патронник пуст",
          "«Оружие к осмотру»: пистолет с открытым затвором и магазин — на контуры стойки"],
         warn="после «Стой» не стрелять — это грубое нарушение"),
    step(9, "Сдача оружия", "оружейный шкаф", "tools/manual/shots/s1_cabinet.png",
         ["Взять пистолет со стойки, ствол держать вниз",
          "Дойти до шкафа",
          "Вставить пистолет в гнездо с зелёной меткой"],
         warn="сдаём только разряженный пистолет: магазин вынут, затвор на задержке"),
]

RESULT = """
<div class="kicker">Конец упражнения</div>
<h1>Оценка</h1>
<p>После сдачи на экране у шкафа — балл из 100, вердикт и разбор: что и когда нарушено, повтор эпизода.</p>
<table style="margin-top:20px">
<tr><td>80 и выше</td><td>«Зачёт»</td></tr>
<tr><td>60 – 79</td><td>«Зачёт с замечаниями»</td></tr>
<tr><td>ниже 60</td><td>«Не зачёт»</td></tr>
<tr class="gross"><td>Грубое нарушение</td><td>0 за пункт (−20) и не выше «с замечаниями»</td></tr>
<tr><td>Мелкое нарушение</td><td>минус несколько баллов</td></tr>
<tr><td>Промах</td><td>−3 за выстрел</td></tr>
<tr><td>Дольше 6 минут</td><td>штраф за время</td></tr>
</table>
<h2>Кратко весь порядок</h2>
<p style="font-size:27px">Шкаф → осмотр → наушники и очки → снаряжение магазина → рубеж → «Заряжай» → «Огонь» → задержка → «Стой» → «Разряжай» → «Оружие к осмотру» → сдача в шкаф.</p>
<div class="tip">Кнопка «Повторить» на экране результата начинает упражнение заново.</div>
"""


def main():
    pages = [("", COVER % img("docs/renders/pistol.png")), ("Управление", CONTROLS), ("Безопасность", SAFETY),
             ("Безопасность", WARNINGS)] + [("Порядок действий", s) for s in STEPS] + [("Итог", RESULT)]
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for i, (section, body) in enumerate(pages, 1):
            html = Path(tmp) / ("p%02d.html" % i)
            html.write_text(page(body, i, len(pages), section), encoding="utf-8")
            png = OUT / ("Page_%02d.png" % i)
            subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                            "--window-size=%d,%d" % (W, H), "--screenshot=%s" % png, html.as_uri()],
                           check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print(png.relative_to(ROOT))


if __name__ == "__main__":
    sys.exit(main())
