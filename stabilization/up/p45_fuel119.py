"""1.1.9 - Fuel: the Metric guide describes the 1.1.9 rules (money categories, fleet efficiency, partial miles,
Unassigned, refunds, typed purchases). Text only; nothing is stored and no figure is calculated here."""

def rep(s, a, b, n=1):
    assert s.count(a) == n, (a[:80], s.count(a))
    return s.replace(a, b)

def patch(s):
    s = rep(s, "['Total billed','everything the cards charged','diesel + DEF + fees']", "['Total billed','everything the cards charged, less refunds and credits','sum of all categories']")
    s = rep(s, "['Billed breakdown','Diesel, DEF and Fees with their share of Total billed',''],['Fees','everything billed that is not diesel or DEF','total billed − diesel − DEF']",
            "['Billed breakdown','Diesel, DEF, Reefer, Fees, Other charges, Refunds and credits. Every line is in one category only; together they are Total billed',''],['Fees','card and transaction fees',''],['Refunds and credits','money given back. Gallons are taken off only when the refund itself has gallons; a credit of money only changes no gallons',''],"
            "['Fleet MPG','all trucks with complete miles and diesel together; not an average of the trucks','sum of miles ÷ sum of diesel gallons'],['All-in $ / mi','the same trucks, the same definition as the $/mi column','(diesel + DEF + fees) ÷ miles'],['Diesel $ / mi','the same trucks, diesel only','diesel cost ÷ miles'],['Left out of fleet efficiency','trucks with partial or no miles, trucks with no diesel, Not ours, Unassigned, reefer fuel','']")
    s = rep(s, "['Not ours','counted in every total, raises no warnings','']", "['Not ours','counted in Total billed; not in fleet MPG or $/mi; raises no warnings',''],['Unassigned','purchases without a truck number; counted in Total billed; “Assign truck…” puts them on a truck',''],['Purchase date','the day at the fuel station (Relay work date); the processing time stamp is kept on every line','']")
    s = rep(s, "['$/mi','cost per mile','total billed ÷ miles'],['MPG','miles per diesel gallon bought','miles ÷ diesel gallons']",
            "['$/mi','cost per mile; reefer fuel and other charges are not counted','(diesel + DEF + fees) ÷ miles'],['MPG','miles per diesel gallon bought; reefer gallons are never counted','miles ÷ diesel gallons'],['partial','miles are recorded for only some of the uploaded days, so MPG and $/mi are not shown as figures',''],['–','no record (not the same as 0)','']")
    s = rep(s, "DRIVER_UNLINKED:'the card driver is not linked to a PCS driver (information only)'};",
            "DRIVER_UNLINKED:'the card driver is not linked to a PCS driver (information only)',CREDIT_QTY:'a refund or credit that has gallons on it but no negative sign – its gallons are not counted until it is checked',MANUAL_DUP:'a purchase typed in PCS has the same truck, day and gallons as a Relay purchase – choose Keep both or Count Relay only'};")
    s = rep(s, "'miles are missing for part of the uploaded days, so MPG and $/mi are not checked'", "'miles are missing for part of the uploaded days, so MPG and $/mi are shown as “partial” and the truck is left out of fleet efficiency'")
    return s
