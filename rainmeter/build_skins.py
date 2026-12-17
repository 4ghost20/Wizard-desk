# build_skins.py - writes the Rainmeter .ini files for you.
# The skins repeat the same block six times; Python does the boring part.
#
#   python build_skins.py

import os

ITEMS = 6   # must match ITEMS_PER_LIST in feeder/config.py

# name of skin folder: (title shown on the widget, feeder file, has region tabs?)
SKINS = {
    "Deals": ("Merchant's Ledger", "deals", False),
    "Free":  ("Gifts of the Realm", "free", False),
    "News":  ("Chronicles", "#Region#", True),
}

TABS = [("KE", "kenya"), ("AF", "africa"), ("WORLD", "world"), ("EU", "europe"),
        ("ASIA", "asia"), ("AM", "americas"), ("BIZ", "business"), ("GAME", "gaming")]


def header(title, has_tabs):
    text = f"""[Rainmeter]
Update=1000
AccurateText=1
DynamicWindowSize=1

[Metadata]
Name=Wizard Desk - {title}
Author=Musa Maro (github.com/4ghost20)

[Variables]
@include=#@#Variables.inc
"""
    if has_tabs:
        text += "Region=kenya\n"
    return text


def measures(file_name):
    pattern = "(?siU)" + "#Item#.*" * ITEMS + "<updated>(.*)</updated>"
    text = f"""
[MeasureFeed]
Measure=WebParser
URL=#Server#/{file_name}.txt
RegExp={pattern}
UpdateRate=600
CodePage=65001
ForceReload=1
"""
    for n in range(1, ITEMS + 1):
        first = (n - 1) * 3
        for letter, offset in (("T", 1), ("P", 2), ("U", 3)):
            text += f"""
[Measure{letter}{n}]
Measure=WebParser
URL=[MeasureFeed]
StringIndex={first + offset}
"""
    text += f"""
[MeasureUpdated]
Measure=WebParser
URL=[MeasureFeed]
StringIndex={ITEMS * 3 + 1}
"""
    return text


def meters(title, has_tabs):
    text = """
[StyleItem]
FontFace=#BodyFace#
FontSize=#TextSize#
FontColor=#Ink#
AntiAlias=1
ClipString=2
X=18
Y=10R
W=(#Width#-36)
InlineSetting=Color | #Dim#
InlinePattern=\\n(.*)$
DynamicVariables=1
MouseOverAction=[!SetOption #CURRENTSECTION# FontColor "#Glow#"][!UpdateMeter #CURRENTSECTION#][!Redraw]
MouseLeaveAction=[!SetOption #CURRENTSECTION# FontColor "#Ink#"][!UpdateMeter #CURRENTSECTION#][!Redraw]

[MeterBack]
Meter=Shape
Shape=Rectangle 1,1,(#Width#-2),(#Height#-2),14 | Fill Color 0,0,0,0 | StrokeWidth 5 | Stroke Color #GlowSoft#
Shape2=Rectangle 3,3,(#Width#-6),(#Height#-6),12 | Fill Color #Panel# | StrokeWidth 1.5 | Stroke Color #Glow#
Shape3=Line 18,42,(#Width#-18),42 | StrokeWidth 1 | Stroke Color #Gold#
"""
    text += f"""
[MeterTitle]
Meter=String
Text={title}
FontFace=#FontFace#
FontSize=#TitleSize#
FontColor=#Gold#
StringStyle=Bold
AntiAlias=1
InlineSetting=Shadow | 0 | 0 | 6 | #Glow#
X=18
Y=14
"""
    first_y = 52
    if has_tabs:
        first_y = 84
        x = 18
        for label, region in TABS:
            text += f"""
[MeterTab{label}]
Meter=String
Text={label}
FontFace=#FontFace#
FontSize=8
FontColor=#Dim#
AntiAlias=1
X={x}
Y=50
LeftMouseUpAction=[!WriteKeyValue Variables Region {region}][!Refresh]
"""
            x += len(label) * 9 + 14
    for n in range(1, ITEMS + 1):
        y_line = f"Y={first_y}\n" if n == 1 else ""
        text += f"""
[MeterItem{n}]
Meter=String
MeterStyle=StyleItem
MeasureName=MeasureT{n}
MeasureName2=MeasureP{n}
Text=%1#CRLF#%2
LeftMouseUpAction=["[MeasureU{n}]"]
{y_line}"""
    text += """
[MeterUpdated]
Meter=String
MeasureName=MeasureUpdated
Text=updated %1
FontFace=#FontFace#
FontSize=8
FontColor=#Dim#
AntiAlias=1
X=(#Width#-18)
Y=(#Height#-24)
StringAlign=Right
"""
    return text


for folder, (title, file_name, has_tabs) in SKINS.items():
    path = os.path.join("WizardDesk", folder)
    os.makedirs(path, exist_ok=True)
    content = header(title, has_tabs) + measures(file_name) + meters(title, has_tabs)
    with open(os.path.join(path, folder + ".ini"), "w", encoding="utf-16") as f:
        f.write(content)
    print("wrote", path)