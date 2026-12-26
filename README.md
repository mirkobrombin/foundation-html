# html

Reads HTML as browsers do, finds elements with selectors of CSS and makes pages of strangers safe, for Foundation programs.

- `Parse` reads a whole page into a `Document`, a tree of nodes. It follows the current HTML standard for every page, also for broken
  ones, so it never fails. `ParsePart` reads a part of a page and `ParseWithin` one that belongs within an element such as `tr`.
- `ParseSelector` reads a selector of CSS. `Select` finds all elements it is for, `SelectFirst` the first one, and `Matches` tells
  whether it is for one element. Names, classes, attributes, `>`, `+`, `~`, `:not`, `:is`, `:where`, `:has`, `:nth-child` with `of`
  and the others that count places all work.
- `Kind`, `Name`, `Attribute`, `HasWord`, `Text` and `Data` tell what a node is. `Parent`, `First`, `Next` and the like go from one to
  another, and `Each` visits them all.
- `NewElement`, `NewText`, `Append`, `InsertBefore`, `Remove`, `Unwrap`, `SetText` and `SetAttribute` change a page. Words that you
  put in stay words, whatever is in them.
- `Html`, `HtmlOf` and `HtmlWithin` write a page or a part of it.
- `Clean` takes everything out of a text that its `Rules` do not let stay. `Writing` has rules for comments and articles, and
  `WordsOnly` leaves no element at all. `Allow`, `AllowAttribute` and `AllowScheme` add to them. Programs, styles, frames, SVG and
  MathML never stay, whatever the rules say.

How long reading takes grows with the size of the page, also for pages made to be slow. Elements within each other count up to a
depth of 512. Programs do not run.

## Use

```
dependency html ^0.1.0 registry foundation
```

```foundation
import html

fn main() i32 {
    const page = html.Parse("<ul><li>One<li class=new>Two <b>2</b></ul>")
    const selector = html.ParseSelector("li.new") else fault {
        print(fault.Message)
        return 1
    }
    const node = page.SelectFirst(page.Root(), selector) else {
        return 1
    }
    print(page.Text(node))
    const comment = "<p onclick=a()>Hi<script>b()</script>"
    print(html.Clean(comment, html.Writing()))
    0
}
```

The tests read the 7042 examples of `html5lib-tests` for the pieces of a page and 1962 trees of `web-platform-tests`. Left out are
11 of those trees that show a page after its programs ran, or after a `select` copied its option. `gen/main.py` writes both to
`testdata`. Hundreds of random selectors were made with `gen/pages.py`, which asks `soupsieve` what they find.

## License

MIT OR Apache-2.0. The examples in `testdata` keep the licenses that are next to them.
