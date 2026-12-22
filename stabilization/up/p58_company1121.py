"""1.1.21 - every company is its own workspace.
Built-in lists that belong to one company (the old dispute spreadsheet, the truck-alias list) are no longer given to
any other company. Training shows the name of the company that is open, and what a user's browser remembers
(training progress, hidden cards, mileage titles, hidden CSA boxes) is kept per company."""
def patch(s):
    assert s.count('v1121K') == 0 and s.count('v965Seed') == 0
    def rep(a, b, n=1):
        nonlocal s
        assert s.count(a) == n, (s.count(a), a[:70]); s = s.replace(a, b)
    # the old dispute spreadsheet is one company's: it is imported there only
    rep("function v147AutoImport(){\n if(db.legacyDispImported)return;",
        "function v147AutoImport(){\n if(String(activeCompany||'').toLowerCase()!=='westmore')return;\n if(db.legacyDispImported)return;")
    # the built-in truck aliases are one company's
    rep("function v965Alias(){", "function v965Seed(){try{return String(activeCompany||'').toLowerCase()==='westmore'?V965_ALIAS_SEED:{};}catch(e){return {};}}\n"
        "/* a browser-remembered setting belongs to the company it was made in (the first company keeps its existing keys) */\n"
        "function v1121K(k){let c='';try{c=String(activeCompany||'').toLowerCase();}catch(e){}return (!c||c==='westmore')?k:k+'@'+c;}\n"
        "function v1121Co(){let c='',n='';try{c=String(activeCompany||'');n=String((companyProfiles[c]&&companyProfiles[c].name)||companies[c]||'');}catch(e){}\n"
        " if(c.toLowerCase()==='westmore'||!n)return c.toLowerCase()==='westmore'?'Westmore':(n||'Company');\n"
        " n=n.replace(/[,.]?\\s+(LLC|L\\.L\\.C\\.|INC|INC\\.|CORP|CORP\\.|CO|CO\\.|LTD)\\.?$/i,'').trim();if(n===n.toUpperCase())n=n.toLowerCase().replace(/(^|[\\s&-])([a-z])/g,(m,a,b)=>a+b.toUpperCase());return n||'Company';}\n"
        "function v965Alias(){")
    rep("return Object.assign({},V965_ALIAS_SEED,a);}", "return Object.assign({},v965Seed(),a);}")
    rep("db.truckAlias=Object.assign({},V965_ALIAS_SEED);seeded=true;", "db.truckAlias=Object.assign({},v965Seed());seeded=true;")
    # Training: the open company's name; progress remembered per company
    rep("<h2>Westmore Driver & Office Training</h2>", "<h2>${H(v1121Co())} Driver & Office Training</h2>")
    rep("'tmsTrain:'+k", "v1121K('tmsTrain:'+k)", 2)
    rep("'tmsCardHide:'+v91UK()", "v1121K('tmsCardHide:'+v91UK())", 2)
    rep("'pcsMileTitle'", "v1121K('pcsMileTitle')", 3)
    rep("'tmsCsaHide'", "v1121K('tmsCsaHide')", 2)
    return s
