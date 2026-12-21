"""1.1.18 - Fuel toolbar: the Fuel settings gear matches the icons next to it.
The gear is the one from the app's own icon set (pcs-gear), drawn in the button's own grey (the same as the help icon),
24 x 24 like every other toolbar icon. Same button class as before, so box, hover, pressed and spacing are the shared ones."""
def patch(s):
    assert s.count('V1118') == 0
    a = s.index("b.innerHTML='<svg viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.9\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><circle cx=\"12\" cy=\"12\" r=\"3\"/><path d=\"M19.4 15a1.7")
    b = s.index("</svg>';", a) + len("</svg>';")
    assert s.count("b.id='fa9-setBtn'") == 1 and b - a < 1200
    gear = ('<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="currentColor" fill-opacity=".42" stroke="currentColor" stroke-width="2"/>'
            '<path d="M12 1v4m0 14v4M1 12h4m14 0h4M4 4l3 3m10 10 3 3M20 4l-3 3M7 17l-3 3" fill="none" stroke="currentColor" stroke-width="3"/>'
            '<circle cx="12" cy="12" r="3" fill="#edf3f6" stroke="currentColor"/></svg>')
    s = s[:a] + "/*V1118*/b.innerHTML='" + gear + "';" + s[b:]
    a = ".fa9 .v119-dlg .v1116-box{width:min(720px,100%)}"
    assert s.count(a) == 1
    # the same rules the help button has (box, grey, hover), under a class of the same weight
    s = s.replace(a, ".fa9 .tabs .v1118-g{width:36px;height:32px;padding:0;margin:0;border:1px solid transparent;border-radius:5px;display:inline-grid;place-items:center;background:transparent;font-size:0;color:var(--mut)}"
                     ".fa9 .tabs .v1118-g svg{width:24px;height:24px;display:block}.fa9 .tabs .v1118-g:hover{background:var(--hover)}" + a)
    a = "b.className='ib v30-cbi';b.id='fa9-setBtn';"
    assert s.count(a) == 1
    s = s.replace(a, "b.className='ib v30-cbi v1118-g';b.id='fa9-setBtn';")
    return s
