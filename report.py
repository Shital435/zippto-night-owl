import duckdb
from reportlab.lib.pagesizes import A4
from reportlab.platypus import *
from reportlab.lib.styles import getSampleStyleSheet
s=getSampleStyleSheet(); P=lambda t,k='BodyText':Paragraph(t,s[k])
def T(r): return Table(r,style=[('GRID',(0,0),(-1,-1),.4,'grey'),('BACKGROUND',(0,0),(-1,0),'#eeeeee'),('FONTSIZE',(0,0),(-1,-1),9)],spaceBefore=4,spaceAfter=6)
x=[P('CFO memo: night delivery, 28 Sep to 22 Nov 2026','Title'),
P('<b>Decision:</b> end free night delivery, keep nights in Bengaluru and Mumbai on a 4-week watch, and pause or shrink them in Gurugram and Hyderabad.'),
P('<b>Do nights burn cash? Yes, today.</b> Night contribution is Rs -21.52 per order (day: Rs 97.17), about Rs 6.3 lakh lost in 8 weeks. Before store cost a night order earns about Rs 49; the Rs 2,300 store-night cost adds about Rs 70 per order.'),
T([['City','Night CM/order now (Rs)','Orders per store-night now','Est. 8-week CM at Rs 25 fee (Rs)'],['Bengaluru','-1.77','45.0','about +72,000'],['Mumbai','-9.41','40.1','about -9,000'],['Gurugram','-50.65','23.4','about -2.2 lakh'],['Hyderabad','-52.14','22.6','about -2.1 lakh']]),
P('<b>Free delivery buys orders at a loss.</b> It raised night orders per user by 14.85% (0.747 vs 0.650), but did not bring clearly more users into nights (21.5% vs 21.2%). Night margin per assigned user, before store cost, fell from Rs 40.3 to Rs 27.8 (-31%).'),
P('<b>Is a habit forming? Not proven.</b> 85.72% of night customers ordered at night again. But only about a third (27-34%) of a starting group orders at night in any later week (flat, so a loyal core exists), and weekly night orders fell from 3,946 in week 1 to 3,538 in week 8 (-10%). Day orders held at about the pre-launch level.'),
P('<b>Service:</b> nights are more often on time (80.3% vs 66.6%) but refunded more (2.72% vs 1.81% of GMV). Check night refund reasons.'),
P('<b>Next 4 weeks:</b> (1) Charge Rs 25 at night. (2) Require about 38 orders per store-night: Bengaluru clears it in the estimate, Mumbai is just short. (3) In Gurugram and Hyderabad, test 2 night stores instead of 4; this works only if most demand moves to the open stores and delivery times hold.'),
P('<i>Limits:</i> the Rs 25 estimates scale up the control group and assume store costs and behaviour stay the same. Margins exclude refunds, as the cost sheet defines net revenue; subtracting them gives night Rs -34.44 and day Rs 86.76.'),
PageBreak(),P('Answers to the 12 questions','Heading1')]
for b in open('answers.md').read().split('\n## ')[1:]:
    title=b.split('\n')[0]; res=b.split('```')[1].strip('\n'); sql=b.split('```sql\n')[1].split('```')[0]
    x+=[P(title,'Heading3'),Preformatted(res,s['Code']),Preformatted(sql,s['Code'],maxLineLength=85)]
x+=[P('Cleaning notes','Heading2'),P('340,249 raw rows. 3,702 duplicate order_id rows removed (deduplicated first, then test orders dropped). 102,224 legacy_pos rows were UTC and shifted by +5:30. City spellings mapped to 4 names. Cancelled orders excluded. Refunds joined to their original order and dated by that order. Store cost covers 16 night stores x 56 nights. Queries: clean.sql and questions.sql in the repo.')]
SimpleDocTemplate('report.pdf',pagesize=A4,leftMargin=40,rightMargin=40,topMargin=36,bottomMargin=36).build(x)
