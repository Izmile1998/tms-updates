"""1.1.12 - Penske Special Invoice: a unit with more than one charge row. Only the first row carries the unit
number; the following rows (for example "3/28/26 PROCESSING FEES $35.00") start with the date. They were skipped,
so the invoice was read short. Each such row is now read as its own charge on the same unit. No storage change."""
def patch(s):
    assert s.count('V1112') == 0
    a = "  if(cur&&(m=/^(\\S+)\\s+(?:PLATE|TAG|\\S+)\\s+([A-Z][a-z]+ \\d{1,2}, \\d{4})\\s+(\\d{1,2}:\\d\\d\\s*[AP]M)\\s+(VID\\.\\S+)"
    assert s.count(a) == 1
    b = "  /* V1112 */if(cur&&(m=/^(\\d{1,2}\\/\\d{1,2}\\/\\d{2,4})\\s+(.+?)\\s+(?:[A-Z]{2}\\s+)?\\$/.exec(l))){const u=cur.unit;flush();const a=liAmts(l);cur={unit:u,date:liMD(m[1]),desc:m[2].trim(),tot:a.length?a[a.length-1]:0,rows:[],cat};return;}\n"
    return s.replace(a, b + a)
