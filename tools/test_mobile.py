"""Run after build_game.py with PySide6 Essentials (offscreen, synthetic services)."""

import os
import sys
import json
import hashlib
import xml.etree.ElementTree as ET

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QUICK_BACKEND", "software")
from pathlib import Path
from PySide6.QtCore import QUrl, QResource, Qt, QPoint, QFile, QIODevice
from PySide6.QtGui import QGuiApplication
from PySide6.QtQuick import QQuickView
from PySide6.QtQml import QQmlExpression, QQmlEngine, QQmlComponent
from PySide6.QtTest import QTest

app = QGuiApplication([])
game = sys.argv[1]
base = Path("games") / game
version = json.loads((base / "manifest.json").read_text())["version"]
package = base / "dist" / f"{game}-{version}.rcc"
digest = hashlib.sha256(package.read_bytes()).hexdigest()
assert digest == Path(str(package) + ".sha256").read_text().split()[0]
mount = "/mods/" + game
assert QResource.registerResource(str(package.resolve()), mount)
files = ET.parse(base / "mod.qrc").findall(".//file")
for entry in files:
    src = entry.text.strip()
    alias = entry.get("alias", src)
    file = QFile(":" + mount + "/" + alias)
    assert (
        file.open(QIODevice.ReadOnly)
        and bytes(file.readAll()) == (base / src).read_bytes()
    ), src
print(game, version, len(files), "resources", package.stat().st_size, "bytes", digest)
v = QQuickView()
e = v.engine()
comp = QQmlComponent(e)
comp.setData(
    b"""import QtQuick
QtObject {
 property var strings: ({})
 property var data: ({})
 property real scale: 1
 property bool dark: true
 property bool reduced: false
 property int audio: 0
 property int pulses: 0
 property double rng: 77
 function nextInt(lo,hi){rng=(1664525*rng+1013904223)%4294967296;return lo+(rng%(hi-lo+1))}
 signal changed()
 signal actionPressed(string action, real value)
 property string held: ""
 function isPressed(action){return held===action}
 function actionForKey(key,scan,text){return held}
 function color(k){return ({"color.primary":"#d59b62","color.accent":"#9bca88","color.special":"#f8c167","color.background":dark?"#160e0a":"#faf8f5","color.text":dark?"#faf8f5":"#160e0a","color.textMuted":dark?"#d9d7d3":"#57514d","color.border":"#735844","color.surfaceRaised":dark?"#322017":"#eee5da"})[k] || (dark?"#442d22":"#dbcec0")}
 function number(k){if(k.indexOf("Scale")>=0)return 1;return ({"metric.font.xs":10,"metric.font.sm":11,"metric.font.md":12,"metric.font.lg":14,"metric.font.xl":16,"metric.font.2xl":18,"metric.control.sm":36,"alias.card.padding":16,"alias.card.gap":12,"alias.page.padding":16,"alias.card.radius":10,"alias.card.borderWidth":1})[k]*(k.indexOf("font")>=0?scale:1)||8}
 function surface(k){return {}}
 function text(k,f){return strings[k]||f||k}
 function value(k,f){return k==="reducedMotion"?reduced:f}
 function load(){return !!(data.snapshotJson || data.board)}
 function get(k,f){return data[k]===undefined?f:data[k]}
 function set(k,v){data[k]=v}
 function save(){return true}
 function playEffect(){audio++;return true}
 function preload(){}
 function playMusic(){}
 function stopMusic(){}
 function light(){pulses++}
 function medium(){pulses++}
 function heavy(){pulses++}
}""",
    QUrl("file:///fixture.qml"),
)
svc = comp.create()
for n in "GameSave GameTheme GameI18n GameSettings Haptics GameAudio GameRandom GameInput GameStats GameEvents Achievements Lifecycle".split():
    e.rootContext().setContextProperty(n, svc)
wait = QTest.qWait


def lang(l="tr", scale=1):
    svc.setProperty(
        "strings", e.toScriptValue(json.loads((base / f"i18n/{l}.json").read_text()))
    )
    svc.setProperty("scale", scale)
    svc.changed.emit()
    wait(80)


lang()
v.setResizeMode(QQuickView.SizeRootObjectToView)
v.resize(360, 640)
v.setSource(QUrl("qrc:" + mount + "/Main.qml"))
r = v.rootObject()
assert r
v.show()
wait(350)


def js(code):
    ex = QQmlExpression(QQmlEngine.contextForObject(r), r, code)
    val = ex.evaluate()[0]
    if ex.hasError():
        raise ValueError(ex.error().toString())
    return val.toVariant() if hasattr(val, "toVariant") else val


def shot(tag):
    if len(sys.argv) > 2:
        assert v.grabWindow().save(str(Path(sys.argv[2]) / (game + "-" + tag + ".png")))


def size(w, h):
    v.resize(w, h)
    wait(100)


def click(x, y):
    QTest.mouseClick(v, Qt.LeftButton, Qt.NoModifier, QPoint(round(x), round(y)))
    wait(80)


def key(k):
    QTest.keyClick(v, k)
    wait(80)


def harvest_pocket():
    def pos(i=0):
        return QPoint(
            *map(
                round,
                js(
                    f"var c=farmGrid.children[{i}];var p=c.mapToItem(root,c.width/2,c.height/2);[p.x,p.y]"
                ),
            )
        )

    assert js(
        "farmGrid.mapToItem(scroll,0,0).y+farmGrid.children[0].height*2+5 <= scroll.height"
    )
    # GameInput emits before QQuickWindow delivers the same raw key.
    js("GameInput.held='move_right';GameInput.actionPressed('move_right',1)")
    key(Qt.Key_Right)
    js("GameInput.held=''")
    assert js("selectedPlot===1"), "duplicate movement"
    key(Qt.Key_Left)
    p = pos()
    dev = QTest.createTouchDevice()
    t = QTest.touchEvent(v, dev)
    t.press(0, p, v).commit()
    wait(60)
    t.stationary(0).press(1, pos(1), v).commit()
    wait(60)
    t.release(1, pos(1), v).stationary(0).commit()
    wait(50)
    t.release(0, p, v).commit()
    wait(80)
    assert js("energy===16")
    QTest.mousePress(v, Qt.LeftButton, Qt.NoModifier, p)
    wait(1050)
    QTest.mouseRelease(v, Qt.LeftButton, Qt.NoModifier, p)
    wait(80)
    assert js('panel==="tools" && energy===16')
    key(Qt.Key_Back)
    assert js("!panel && energy===16")
    p = pos(8)
    QTest.mousePress(v, Qt.LeftButton, Qt.NoModifier, p)
    for y in range(0, 180, 12):
        QTest.mouseMove(v, p - QPoint(0, y), 25)
    QTest.mouseRelease(v, Qt.LeftButton, Qt.NoModifier, p - QPoint(0, 180))
    wait(250)
    assert js("energy===16 && scroll.contentY>0")
    js("scroll.cancelFlick();scroll.contentY=200; switchTab(2)")
    wait(300)
    js("scroll.contentY=80;switchTab(1);switchTab(0)")
    wait(330)
    assert js("activeTab===0 && Math.abs(scroll.contentY-200)<2")
    js("scroll.contentY=0")
    wait(120)
    p = pos()
    click(p.x(), p.y())
    assert js('energy===15 && plots[0].crop!==""')
    key(Qt.Key_Right)
    key(Qt.Key_Space)
    assert js('energy===14 && plots[1].crop!==""')
    js('openPanel("seeds")')
    wait(120)
    shot("catalogue")
    key(Qt.Key_Escape)
    js("selectedPlot=11")
    size(740, 360)
    wait(250)
    assert js("scroll.y") <= pos(11).y() < js("scroll.y + scroll.height")
    js(
        "worldSeed=7; var a=clone(plots);"
        'a[0]={crop:"carrot",age:1,watered:false,fertilized:false};'
        'a[1]={crop:"turnip",age:0,watered:true,fertilized:false};'
        'a[2]={crop:"carrot",age:3,watered:false,fertilized:false};plots=a'
    )
    assert js(
        'plotInfo(0).indexOf(tr("field_state_dry"))>=0 && farmGrid.children[0].dry && !farmGrid.children[1].dry && !farmGrid.children[2].dry'
    )
    print("farm input PASS")
    size(360, 640)
    js("scroll.contentY=0; selectedPlot=0; GameSettings.reduced=true")
    wait(100)
    js("switchTab(1);switchTab(2);switchTab(0)")
    wait(100)
    assert js("activeTab===0 && !inputLocked")
    js("var a=clone(plots);a[0].age=3;plots=a")
    wait(100)
    assert js("selectedPlotReady && farmActionBar.height===121")
    js("nextDay();nextDay();nextDay();background()")
    wait(2700)
    assert js("day===2 && !nextDayTransitionRunning")
    for locale in ["az", "de", "tr", "en", "es", "fr", "pt", "ja", "zh", "ru"]:
        size(320, 568)
        lang(locale, 1.3)
        assert js("scroll.height>140 && farmActionBar.width<=width")
    svc.setProperty("dark", False)
    wait(80)
    assert js("GameSettings.audio>0 && GameSettings.pulses>0")


def gem_cascade():
    js("tutorial.open=false;tutorialCompleted=true;startLevel(120,true)")
    for w, h in [(320, 568), (360, 640), (640, 360), (740, 360), (900, 500)]:
        size(w, h)
        assert js(
            "cellSize>=26 && actions.mapToItem(root,0,actions.height).y<=height && boardStage.mapToItem(root,0,boardPixelSize).y<=height"
        )
    size(360, 640)

    def center(i):
        return QPoint(
            *map(
                round,
                js(
                    f"var c=grid.children[{i}];var p=c.mapToItem(root,c.width/2,c.height/2);[p.x,p.y]"
                ),
            )
        )

    def drag(p, q):
        QTest.mousePress(v, Qt.LeftButton, Qt.NoModifier, p)
        QTest.mouseMove(v, q, 40)
        QTest.mouseRelease(v, Qt.LeftButton, Qt.NoModifier, q)
        wait(40)

    def snapshot():
        return js("JSON.stringify([board,specials,movesLeft,boosters,score,ice])")

    # GameInput emits before QQuickWindow delivers the same raw key.
    js("GameInput.held='move_right';GameInput.actionPressed('move_right',1)")
    key(Qt.Key_Right)
    js("GameInput.held=''")
    assert js("cursor===1"), "duplicate movement"
    key(Qt.Key_Left)
    before = snapshot()
    key(Qt.Key_H)
    assert js('selected===-1 && hintCells.length>0 && gameState==="Idle"')
    p = center(0)
    drag(p, p - QPoint(30, 0))
    drag(p, center(9))
    assert js('gameState==="Idle" && selected===-1')
    i = js(
        "var n=0;while(n<63 && (n%8===7 || BoardLogic.isLegalSwap(board,specials,n,n+1,8,8)))n++;n"
    )
    drag(center(i), center(i + 1))
    wait(580)
    assert snapshot() == before and js("gameState==='Idle'")
    js('activateBooster("cross")')
    QTest.mousePress(v, Qt.LeftButton, Qt.NoModifier, p)
    wait(60)
    assert js("Object.keys(preview).length===15")
    key(Qt.Key_Back)
    QTest.mouseRelease(v, Qt.LeftButton, Qt.NoModifier, p)
    wait(60)
    assert snapshot() == before and js(
        'boosterMode==="" && !Object.keys(preview).length'
    )
    js('activateBooster("hammer");requestSwipe(0,40,0)')
    assert js('gameState==="Clearing" && clearingCells[0]===1')
    js("prepareForBackground()")
    js("loadGame()")
    assert snapshot() == before, "booster rollback"
    js("togglePause();startShuffle(true);prepareForBackground()")
    js("loadGame()")
    assert snapshot() == before, "shuffle rollback"
    js(
        "togglePause();var sp=specials.slice();sp[10]=3;sp[11]=1;specials=sp;snapshotForSave()"
    )
    before = snapshot()
    p = center(10)
    QTest.mousePress(v, Qt.LeftButton, Qt.NoModifier, p)
    wait(960)
    assert js("Object.keys(preview).length>=9")
    QTest.mouseRelease(v, Qt.LeftButton, Qt.NoModifier, p)
    wait(70)
    assert snapshot() == before
    click(p.x(), p.y())
    assert js('selected===10 && gameState==="Selecting"')
    js("requestTap(11);prepareForBackground()")
    js("loadGame()")
    assert snapshot() == before, "swap rollback"
    js(
        "togglePause();requestSwap(10,11);phaseTimer.stop();finishForwardSwap();phaseTimer.stop();commitClear();prepareForBackground()"
    )
    js("loadGame()")
    assert snapshot() == before, "fall rollback"
    print("Gem controls and rollback PASS")

    js("togglePause();snapshotForSave()")

    def saved():
        return js(
            "JSON.stringify([campaignSnapshot(),stableActiveSnapshot(),GameSave.data,GameRandom.rng])"
        )

    returnPoint = saved()
    for lesson, (a, b) in enumerate([(27, 35), (26, 27), (27, 28)]):
        js(f"startLesson({lesson});hintPair()")
        assert js("hintCells.length===1 && selected===-1")
        js("hintPair();activateBooster('hammer');forceSave()")
        assert js("hintCells.length===2 && !boosterMode")
        wait(110)
        shot("practice" + str(lesson))
        js(
            f"requestSwap({b},{a});phaseTimer.stop();finishForwardSwap();phaseTimer.stop();commitClear()"
        )
        assert js("solved && gameState==='PracticeComplete'"), lesson
        js("leaveLesson()")
        assert returnPoint == saved(), lesson
    js("startLesson(1);requestSwap(26,27);prepareForBackground()")
    assert returnPoint == saved()
    print("Workshop PASS")
    # The loader accepts a copied legacy board, preserves gifts and persists the first clear once.
    js(
        "GameSave.data={board:board.slice(),specials:specials.slice(),ice:ice.slice(),level:15,moves:17};loadGame()"
    )
    assert js(
        "level===15 && movesLeft===17 && boosters.hammer===3 && boosters.cross===1"
    )
    js(
        "score=targetScore*2;targetCount=0;targetIce=0;targetCascade=0;targetBombs=0;settleBoard()"
    )
    assert js("levelComplete && boosters.cross===2 && boosters.shuffle===3")
    js("prepareForBackground(); loadGame()")
    assert js("levelComplete && starsByLevel['15']===3")
    gifts = js("JSON.stringify(boosters)")
    js("checkEndState()")
    assert js("JSON.stringify(boosters)") == gifts
    svc.setProperty("dark", False)
    svc.setProperty("reduced", True)
    js("startLevel(120,true);toggleVibrationPreference();toggleSoundPreference()")
    assert js("!soundEnabled && !vibrationEnabled && reducedMotion")
    pulses = js("Haptics.pulses")
    wait(100)
    click(
        *js(
            "var p=hintButton.mapToItem(root,hintButton.width/2,hintButton.height/2);[p.x,p.y]"
        )
    )
    assert js("hintCells.length>0") and js("Haptics.pulses") == pulses
    for locale in ["tr", "de", "az", "en", "fr", "ru", "ja", "pt", "es", "zh"]:
        lang(locale, 1.3)
        for w, h in [(320, 568), (640, 360)]:
            size(w, h)
            assert js(
                "cellSize>=26 && statusText.y>=header.height && actions.y+actions.height<=page.height"
            )
    print("Gem restore, rewards and large text PASS")


if game == "harvest_pocket":
    harvest_pocket()
elif game == "gem_cascade":
    gem_cascade()
else:
    raise ValueError(game)
v.close()
v.setSource(QUrl())
wait(25)
