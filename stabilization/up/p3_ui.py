"""Stage 3 (1.0.957): window minimum widths follow their tool bars, Ctrl+F, per-user column widths, consistent control fonts."""
from p1_sync import rep
def patch(s):
    # per-user column widths (Truck Database, PTI, Chains, Ready Units); the old company-wide widths are the starting point
    s = rep(s, "const V92CW={'v92-dbr':'dbCols','v92-pti':'ptiCols','v92-ch':'chCols','v92-ru':'ruCols'};",
        "const V92CW={'v92-dbr':'dbCols','v92-pti':'ptiCols','v92-ch':'chCols','v92-ru':'ruCols'};\n"
        "/* V957: widths are kept per user (db.colw[user][grid]); the old shared widths are only used as the starting point */\n"
        "function v957CW(k,make){const u=v91UK();const all=db.colw&&typeof db.colw==='object'?db.colw:null;let m=all&&all[u];if(!m||!m[k]){if(!make)return (m&&m[k])||db[k]||null;if(!db.colw||typeof db.colw!=='object')db.colw={};m=db.colw[u]=Object.assign({},db.colw[u]);m[k]=Object.assign({},db[k]||{});}else if(make){m=db.colw[u]=Object.assign({},m);m[k]=Object.assign({},m[k]);}return m[k];}\n"
        "function v957CWAll(){const o={};for(const k of Object.values(V92CW))o[k]=v957CW(k,false);return o;}")
    s = rep(s, "  const D=(typeof db!=='undefined'&&db)||{},sig=JSON.stringify(Object.values(V92CW).map(k=>D[k]||null));",
        "  const D=(typeof db!=='undefined'&&db)?v957CWAll():{},sig=JSON.stringify(Object.values(V92CW).map(k=>D[k]||null));")
    s = rep(s, "drag={i:th.cellIndex,x:e.clientX,w:th.getBoundingClientRect().width,k,el:th};if(!db[k])db[k]={};",
        "drag={i:th.cellIndex,x:e.clientX,w:th.getBoundingClientRect().width,k,el:th,m:v957CW(k,true)};")
    s = rep(s, "const want=Math.max(36,Math.round(drag.w+e.clientX-drag.x));db[drag.k][drag.i]=want;v92DbCss();try{const got=drag.el.getBoundingClientRect().width;if(Math.abs(got-want)>1){db[drag.k][drag.i]=Math.max(36,Math.round(want-(got-want)));v92DbCss();}}catch(x){}",
        "const want=Math.max(36,Math.round(drag.w+e.clientX-drag.x));drag.m[drag.i]=want;v92DbCss();try{const got=drag.el.getBoundingClientRect().width;if(Math.abs(got-want)>1){drag.m[drag.i]=Math.max(36,Math.round(want-(got-want)));v92DbCss();}}catch(x){}")
    s = rep(s, "e.preventDefault();e.stopPropagation();if(db[k]){delete db[k][th.cellIndex];if(!Object.keys(db[k]).length)delete db[k];}v92DbCss();",
        "e.preventDefault();e.stopPropagation();{const m=v957CW(k,true);delete m[th.cellIndex];}v92DbCss();")
    js = open('C:/Users/USER/Desktop/PCS/up/v957ui.js', encoding='utf-8').read()
    from p1_inject import anchor
    k = anchor(s)
    s = s[:k] + js + '\n' + s[k:]
    css = ("/* V957: buttons and fields that had no font of their own used the browser's default (Arial 13px); they now use the app's font */\n"
           ".mdi-child :is(button,input,select,textarea){font-family:inherit}\n"
           "/* V957: AAA Lease Reports status line: the review link stays visible at the smallest size; the source summary shortens instead */\n"
           ".aaa-status{min-width:0}.aaa-status>*{min-width:0}.aaa-status .aaa-rv{flex:none}.aaa-status>:not(.aaa-rv){overflow:hidden;text-overflow:ellipsis;white-space:nowrap;flex-shrink:1}\n")
    i = s.index('<style id="v955css">')
    return s[:i] + '<style id="v957css">' + css + '</style>\n' + s[i:]
