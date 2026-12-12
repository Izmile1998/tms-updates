"""1.1.5 - Fuel host: the Fuel window can ask which of its lists changed (Stage G).

sigs() returns the stored text of every Fuel list by name (the strings already held in memory by the local storage
layer - nothing is copied or parsed). The Fuel window compares them with what it loaded; when only the small lists
(conditions/marks, history, notes, driver links) changed on another computer it refreshes those instead of reading
all purchases and miles again. Nothing about saving or syncing changes.
"""

def rep(s, a, b, n=1):
    assert s.count(a) == n, (a[:80], s.count(a))
    return s.replace(a, b)

def patch(s):
    s = rep(s, " rev:()=>{const P=fa9P();return P?'p'+P.rev():null;},\n",
               " rev:()=>{const P=fa9P();return P?'p'+P.rev():null;},\n"
               " sigs:()=>{const P=fa9P(),K=STORE+'_fuel';if(!P||!P.has(K))return null;const o={};for(const n of P.names(K))o[n]=P.get(K,n);return o;},\n")
    return s
