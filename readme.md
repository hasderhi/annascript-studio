<img src="src/res/annascriptstudio.png" alt="Logo" width=60>

# annaScript Studio

![Python](https://img.shields.io/badge/Python-3.13.2-blue)
![Version](https://img.shields.io/badge/Version-1.3.3-brightgreen)
![Platform](https://img.shields.io/badge/Platforms-Windows-blue)
![Platform](https://img.shields.io/badge/Platforms-Linux-blue)
![Platform](https://img.shields.io/badge/Platforms-macOS-blue)

![Dependencies](https://img.shields.io/badge/Dependencies-PySide6-lightgrey)
![Dependencies](https://img.shields.io/badge/Dependencies-PySide6_Addons-lightgrey)
![Dependencies](https://img.shields.io/badge/Dependencies-PySide6_Essentials-lightgrey)
![Dependencies](https://img.shields.io/badge/Dependencies-requests-lightgrey)
![Dependencies](https://img.shields.io/badge/Dependencies-packaging-lightgrey)

![Preview Image](preview_image_3.png)

![Preview Image](preview_image_4.png)

![Preview Image](preview_image.png)

![Preview Image](preview_image2.png)

## Introduction

*annaScript* is a simple, easy-to-use markup language that compiles to HTML. It features a rich, simple syntax and an easily extendible macro system. Because *annaScript* uses a minimalistic approach to parse data, realtime compilation is possible without any noticable lag (Average Compile Time: < 30ms).

*annaScript Studio* is a sophisticated editor for *annaScript* with realtime preview.
With it, the language becomes the perfect solution for note taking, especially if you like *markdown* syntax but miss CSS features.

Like mentioned above, extending or adjusting the language is easy due to the macro and theme system. All themes are defined through CSS files. In this repository, you'll find three base themes you can use out of the box, modify or use as template to create new ones.

## Get Started

### Download and Usage

#### Compiled Version (Recommended for Windows)

If you are on Windows, the ```.exe``` version is the easiest way to get started.
Simply download the installer from the latest release and run it. It will not only
install *annaScript* and *annaScript Studio* together but will also register the filetype
```.ascr``` which makes using the editor a lot easier.

#### Python Version (Any other OS)

If you want to use the Python version, simply follow these instructions:

1. Download the source code from the latest release
2. Install all dependencies with ```pip install -r "requirements.txt```
3. Run main.py

You can also build *annaScript Studio* for any other OS using PyInstaller. Make sure to enable dynamic linking in order to comply with the *PySide6* license.

<!-- guide:start -->

### Spell Checking

*annaScript Studio* has built-in spell checking available for the following languages:

- English
- Deutsch
- Español
- Français
- Italiano

To use it, enable in the settings. When a word is unknown, it will be underlined with red dots.

Right clicking the word reveals possible suggestions and the options to ignore the word or add it to the dictionary. The first option is temporary and only lasts for the session, the second one permanently writes the word into the user dictionary. This is useful for words like names, places or other correct phrases not recognized by the spell check.

To access or modify the user dictionary, open `user.txt` in the application's configuration directory. Its location depends on your operating system.

|Operating system|Location|
|----------------|--------|
|Windows|`%APPDATA%\annaScript Studio\dicts\user.txt`|
|Linux|`~/.config/annaScript Studio/dicts/user.txt`|
|macOS|`~/Library/Application Support/annaScript Studio/dicts/user.txt`|

### Syntax and Macros

Most of the syntax is similar to *markdown*, with features extending its functionality. Below you'll find all current elements of *annaScript*'s syntax.

#### Meta tags

These tags that have to be placed at the beginning at the document (but aren't necessary) define meta elements of the document, such as author, title and style. The style tag defines the CSS theme that is linked in the HTML.
Below are all current meta tags available:

```annascript
@title: My Document
@author: Annabeth Kisling
@category: Notes
@keywords: this, is, just, an, example
@include_date: true
@style: default
@darkmode: true
@pagenum: bottom-right-arabic-fractional
```

##### `title`

The title of the document. This does not affect the document contents,
but changes the title of the HTML output. The save-as dialog will also
suggest the file name based on this element value.

##### `author`

The author of the document. This will also create a meta entry in the HTML.

##### `category`

The general category of the document. It does not affect the contents,
but may be useful for organizing your documents.

##### `keywords`

Keywords relating to the document. Like `category`, it does not affect
the contents, but may be useful for organizing your documents.

##### `include_date`

If this tag is set to `true`, the date/time at compilation will be inserted.
This does not effect the document contents in any way, but may be useful for
articles on the web. It follows the [Open Graph Protocol Standard](https://ogp.me/) specifications.

##### `style`

This tag selects the theme of an annaScript document. By default, the
theme is always set to `default`. By using this tag, you can select any
installed theme instead.

##### `darkmode`

Every annaScript theme should have dark and light mode color definitions. By using this tag, you can select the dark version.

##### `pagenum`

This meta tag enables you to insert page numbering in different styles to your document. It accepts the following arguments:

`@pagenum: top/bottom-right/left-arabic/roman_lower/roman_upper-numeric/labeled/fractional`

For example, if you want uppercase roman numbering in the top left corner, you'd use:

`@pagenum: top-left-roman_upper-numeric`

#### Headings

Headings use the same syntax as *markdown*. They are directly equivalent to ```<h1>```-```<h6>``` tags in HTML.

```annascript
# H1 heading
## H2 heading
### H3 heading
#### H4 heading
```

#### Paragraphs

Paragraphs are separated by at least one blank line.

```annascript
This is paragraph one.
It continues here.

This is paragraph two.
```

#### Formatting

Text formatting works by wrapping text in certain characters. Currently, *annaScript* supports **bold**, *italic*, underline and highlighted texts, `code blocks` and sub/superscript.

```annascript
*italic*

**bold**

***both***

==highlight==

`code (single line)`

^^super^^

,,sub,,

_underline_
```

#### Links

Links follow the same syntax as in *markdown* as well.

```annascript
[Visit My Website](http://tk-dev-software.com)
```

#### Code Blocks

The syntax of code blocks is, again, similiar to markdown.
Keyword highlighting is supported for Python, C, C++, C#,
JavaScript and Java. For other languages, basic syntax highlighting
is enabled. If keyword highlighting is desired, the language must be
specified (see example below).

````annascript
```language
name = input("What's your name? ")
print(f"Hello, {name}!")
```
````

**When printing or exporting your document to PDF, make sure your code does not
exceed the available page width. Code that extends beyond the page may be truncated or hidden.**

#### Lists

There is support for ordered and unordered lists, as well as for sub items.

Unordered:

```annascript
- Item A
- Item B
    - Subitem
    - Subitem
```

Ordered:

```annascript
1. First
2. Second
```

#### ToDo Lists

ToDo lists in *annaScript* follow the usual syntax in most markup languages (there is no need to reinvent the wheel).

```annascript
[x] checked
[] unchecked
[ x ] checked
[   ] unchecked
```

#### Markers

Markers are colored text inserts accompanied by either a checkmark (✓) or a cross (✕). They can be inserted using the following syntax:

```annascript
[!green] This is green.
[!yellow] This is yellow.
[!red] This is red.
[!blue] This is blue.
[!example] If the specified color is not supported by your theme, its default accent color will be used.
[!fail] This is red with a cross.
```

If the specified color is not supported by your theme, its default accent color will be used.

#### Macros

Macros are the highlight of *annaScript* and are the easiest to add your own elements to your document. All macros follow the same syntax rules:

```annascript
::type optional-attributes
content inside macro...
::
```

There are a few built-in macros:

```annascript
::box type=danger title="Attention!"
Danger awaits...
::

::box type=warning title="Warning!"
Be warned!
::

::box type=info title="Information"
Be informed!
::

::box type=success
What a success!
::

::progress value=50 max=120
label
::

::quote author="Steve Wozniak"
Never trust a computer you can't throw out a window.
::

::citation
Leitner, C. (2009). *Der Malinche-Komplex: Conquista, Genus, Genealogien.* Wilhelm Fink.
::

::def
(a+b)^^2^^ = a^^2^^ + 2ab + b^^2^^
::

::note
Remember this!
::

::box
Hello, I'm just a box!
::

::center
Centered text
::
```

These macros are equivalent to CSS classes, which makes it easy to add your own. Simply add a new class to your theme CSS file and use its name inside the macro definition.

#### Table of Contents (TOCs)

*annaScript* can automatically generate TOCs from the headings inside a document. Their syntax is as following:

```annascript
::toc depth=3 title="Outline"

::
```

Both the `depth` and `title` parameters are optional. The TOC macro can be inserted wherever desired.

#### Charts

Charts in *annaScript* are also macros declared like mentioned above. Currently, there are two types of charts supported:

- **Pie Charts**: are rendered using CSS gradients and include a legend.
- **Bar Charts**: are also rendered using CSS and currently do not include a legend.

To use charts, first declare a macro using the syntax like above. You'll need to define the type of the macro (pie/bar). You can also set a title shown above the chart.

Then, inside the macro, create a table with two columns (see next chapter for reference). In the first column, define the data label and, in the second column, define the data itself. The data entry must either be a full integer or a float, separated by a dot (".").

**All data entries inside of one pie chart must equal 100, or else the chart will not reflect accurate data.**

```annascript
::chart type=pie title="My awesome pie chart"
|Label 1|20.5|
|Label 2|19.5|
|Label 3|60.0|
::
```

```annascript
::chart type=bar title="My awesome bar chart"
|2023|20000|
|2024|25000|
|2025|27000|
::
```

The compiler will now try and create the selected chart type using the provided data.

If the provided data is faulty, the chart won't be shown and an error message like this will appear instead:

```Error creating chart, check table data!```

If the declared chart type isn't recognized (or if it isn't specified), this error message will be shown:

```Unsupported chart type```

If there is no recognisable data inside the chart macro, this error message will be shown:

```No data provided.```

#### Coordinate systems

Coordinate systems in *annaScript* support displaying points, vectors, geometric objects and mathematical functions. The declaration follows this structure:

```annaScript
::coordinates scale=scale title="title"
|name|type|expression|
::
```

If you do not want to include a label for an object, enter "none" in the first cell.

The `scale` and `title` parameters are optional:

- `scale` determines the visible coordinate range and defaults to `20`.
- `title` specifies an optional title displayed above the coordinate system.

The coordinate system uses the same scale for both axes. Values of `scale` equal to or greater than `2000` are not supported.

Each object is declared on a separate line. Its name, type and expression are enclosed in `|` characters and separated in that order.

##### Supported object types

| Type | Expression format | Description |
|---|---|---|
| `point` | `x,y` | Displays a point at the specified coordinates. |
| `vector` | `x,y` | Displays a vector originating at `(0,0)`. |
| `segment` | `x1,y1;x2,y2` | Displays a line segment between two points. |
| `line` | `x1,y1;x2,y2` | Displays an infinite line through two points. |
| `ray` | `x1,y1;x2,y2` | Displays a ray starting at the first point and passing through the second. |
| `circle` | `cx,cy,r` | Displays a circle with centre `(cx,cy)` and radius `r`. |
| `ellipse` | `cx,cy,rx,ry` | Displays an ellipse with centre `(cx,cy)` and radii `rx` and `ry`. |
| `polygon` | `x1,y1;x2,y2;...` | Displays a polygon using the specified vertices. |
| `angle` | `x1,y1;x2,y2;x3,y3` | Displays an angle defined by three points. |
| `parabola` | Mathematical expression | Displays a parabola. |
| `function` | Mathematical expression | Plots a mathematical function. |
| `area` | Mathematical expression(s) | Plots the area between a function and either the x-axis or another function. |

Coordinates are written as comma-separated pairs (`x,y`). When an object requires multiple points, separate the points using semicolons (`;`).

For an angle, the first point defines one arm, the second point is the vertex, and the third point defines the other arm.

##### Functions

Functions can be plotted by specifying an expression using `x` as the variable:

```annaScript
::coordinates
|f|function|x**2|
::
```

By default, the function is plotted across the visible coordinate range. You can optionally specify a custom domain using `domain=start:end` as a fourth field:

```annaScript
::coordinates
|f|function|x**2|domain=-5:5|
::
```

The specified domain determines the interval over which the function is evaluated.

Multiple functions can be included in the same coordinate system. They are automatically assigned different colours.

##### Parabolas

Parabolas can be plotted by specifying an expression following this syntax:

```annaScript
y**2 = 2x
```

Obviously, instead of `2x`, any correct expression can be used instead. The (optional) specified domain determines the interval over which the function is evaluated.

##### Areas

Areas can be plotted either between a function and the x-axis or between two functions. An optional domain may be entered.

```
::coordinates
|A|area|x**2|domain=0:2|
|B|area|x;x**2|domain=0:1|
|C|area|sin(x)|
::
```

##### Example

The following example demonstrates the available object types:

```annaScript
::coordinates scale=10 title="Example coordinate system"
|A|point|2,3|
|B|point|-2,1|
|v|vector|3,2|
|AB|segment|2,3;-2,1|
|l|line|1,2;-2,-1|
|r|ray|-3,0;2,2|
|c|circle|0,0,3|
|e|ellipse|0,0,4,2|
|P|polygon|-3,-2;0,3;3,-2|
|α|angle|1,0;0,0;0,1|
|p|parabola|y**2 = 2x|
|f|function|x**2|
|g|function|2*x+1|domain=-5:5|
|h|function|0.02x**3|
|I|area|0.01x**3;0.02x**3|domain=0:100|
|none|area|-0.3x**2+4|domain=-3.7:3.7|
::
```

##### Errors and limitations

If an expression contains unsupported characters, annaScript displays the following error:

`Error rendering coordinate system, disallowed character(s) in expression!`

For syntax errors or other problems with an expression, the following message is displayed:

`Error rendering coordinate system, check syntax/expressions!`

A few additional limitations apply:

- Lines, rays and segments use the first two points provided.
- Angles use the first three points provided.
- Polygons require at least three points.
- A line or ray cannot be drawn using two identical points.


#### Tables

Tables are written using the separator ("|"). If there are dashes below the first row, the row becomes a table header.

```annascript
| Name  | Age | Grade |
|-------|-----|-------|
| Alice | 17  | A     |
| Bob   | 16  | B     |
```

Optionally, you can specificy the column's alignment using colons. This follows standard *markdown* syntax.

```annascript
| Name  | Age | Grade |
| :---: | :-- | ----: |
| Alice | 17  |     A |
| Bob   | 16  |     B |
```

<!-- guide:end -->

## Modifying and Developing with annaScript

**Note: This version of annaScript is mainly meant for casual usage. If you want to modify annaScript, I'd recommend using the barebone version [in this repository](https://github.com/hasderhi/annascript)**

### Overview

When I started creating *annaScript*, it was because I was fed up with taking notes at school in Word and struggling with its formatting system. I tried using *markdown* but quickly realised that it was missing some features like sub/superscript or macros. Also, it was a problem that different *markdown* engines used different syntax versions.

Because of this, I decided to build my own markup language - *annaScript* was born. The engine itself is really basic and features the typical "interpreted language" features like a simple parser, tokenizer, AST nodes and a HTML renderer. However, because this language is very much tailored to my own specific needs, I decided to keep it easily customiziable so anyone can adjust the syntax to their likings.

### Macros and Themes

If you simply want to create your own elements, you don't need to modify the engine itself. You can simply create your theme (or modify an existing one) and add your macro's CSS definitions inside a CSS class.

Creating and using your own themes is really simple: Navigate to the ```/themes``` folder and create a new folder with your desired theme name (e.g. "myTheme"). Inside that folder, create two CSS files: ```light.css``` and ```dark.css```. Now, you can write your own style definitions for your documents. My recommendation is to start of by modifying one of the built-in themes to understand what elements need to have style attributes.

With the new theme created, import and use it in your document by placing this meta tag at the top:

```@style: myTheme```

Optionally, you can also use dark mode (default is light):

```@darkmode: true```

## Information

This project is the counter part to *annaScript*, the barebones version of annaScript without the editor. Check it out [on its GitHub repository](https://github.com/hasderhi/annascript)!

Whilst *annaScript* itself isn't using any external dependencies, *annaScript Studio* uses *PySide6* for its GUI. All Qt libraries are used with dynamic linking, which complies with the license.

All *annaScript* compiler source code and the built-in themes are made by the author and subject to her copyright. All code is released under the MIT-License (see ```license.md```) and therefore allows anyone to modify, copy, use or release it under the condition the author's work is credited and the license is included.

If you created a theme and think it could be useful for others, feel free to make a pull request to the repo!

## Author

Annabeth Kisling

[annabeth@tk-dev-software.com](mailto:annabeth@tk-dev-software.com)

[tk-dev-software.com](https://tk-dev-software.com)
