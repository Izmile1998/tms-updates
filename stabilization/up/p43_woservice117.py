"""1.1.7 - Work Order > Add Service and Payment Method; Maintenance Reports > Payments (owner's request).

(1) Add Service: the service box opens a grouped list (Custom Service pinned on top, then Maintenance, Tire Services,
    Brake & Drivetrain, Engine & Systems, Other Services, each with its own sub-list and drawn icons). The grouping is
    display only: stored service names are unchanged, typing still filters, an unknown name is saved as a custom service.
(2) Payment Method, on work orders created with this build or later: N/A, Comcheck, Zelle, Credit Card or typed text.
    Always empty when the panel opens. Required when Qty x Unit Cost is above $0 (N/A is then not offered); a $0 line
    is saved as N/A by itself. The Services table gets a Payment Method column; the work order window shows it too.
(3) Maintenance Reports gets a fourth tab, Payments: one row per paid service line, read from the work orders.
Storage: one optional field on a service line (payMethod) and a marker on the work order (payV). No database change,
no change to any existing work order or line.
"""
import os
D = os.path.dirname(os.path.abspath(__file__))

def patch(s):
    assert s.count('V117') == 0 and s.count('v117-') == 0
    css = open(os.path.join(D, 'v117_woservice.css'), encoding='utf8').read()
    js = open(os.path.join(D, 'v117_woservice.js'), encoding='utf8').read()
    assert '</script' not in js and '</style' not in css
    a = '</script>\n</head>\n<body>'        # the page's own head (other '</head>' are inside print templates)
    assert s.count(a) == 1
    s = s.replace(a, '</script>\n<style id="v117css">\n' + css + '</style>\n</head>\n<body>')
    # the app runs inside one closed scope; the new code goes at the very end of it, after every older layer
    i = s.index('/* ---------- V927 / V937: Estimates window'); j = s.index('</script>', i); k = s.rindex('})();', i, j)
    return s[:k] + js + '\n' + s[k:]
