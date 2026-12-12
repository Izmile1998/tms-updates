"""1.0.993 - Fuel host: cloudLive() tells the Fuel window whether this computer is connected and up to date with the
cloud. The Fuel window saves a truck's first Condition only then, so it never writes over a value another computer set."""

def rep(s, a, b, n=1):
    assert s.count(a) == n, (a[:80], s.count(a))
    return s.replace(a, b)

def patch(s):
    s = rep(s, " canWrite:()=>{try{return !!signedIn&&fa9Mode()==='edit';}catch(e){return false;}},",
            " cloudLive:()=>{try{if(!(cloud&&cloud.on&&cloud.live)||cloud.offline)return false;const C=v963Counts();return !(C.pend.length||C.bad.length||C.cache.length);}catch(e){return false;}},\n"
            " canWrite:()=>{try{return !!signedIn&&fa9Mode()==='edit';}catch(e){return false;}},")
    return s
