import sys; sys.path.insert(0,'/tmp/ctimg/work')
from find import find
Q={'00':["watch the snow fall","things I would never forget","never going to forget"],'01':["been so ignorant","escape from it"],'02':["Hard labour","last full year"],'03':["slept in Tokyo for the first","no worries in the world"],
'04':["whoring","Girls are like that","too stuffy"],'05':["thinking about quitting this","Compassion?"],'06':["Mom and Dad about Michael"],'07':["hundreds of millions","aren't worth much in this country"],
'08':["bright and upbeat","best Michael could do"],'09':["If you need money...","that I'd quit?"],'10':["nice for dinner tonight","have others doing things"],'11':["finish that exchange","different light"],
'12':["Are you a squirrel","They're Chinese.","validate Korean"],'13':["fake a smile","first time she called me Jing"],'14':["nice and honest kid","get another chance"],'15':["speak with Emi and Kanna"],
'16':["management pro","run this business right now"],'17':["thought about it realistically","trembled in the cold"],'18.5':["odd appeal","some kind of awakening"],'18':["something silly on my birthday","sixteenth birthday"],
'19':["Michael Jackson double","everyone is doing well"],'20':["wasted our time working","fundamental difference"],'21':["find another job here","only he wasn't laughing"],'22':['"Good work."',"no more reason for us to live"],
'23':["since we sat there together","seen snow in Japan"],'24':["Dreams and goals...","more important than dreams"],'25':["going to do after this","did not want me to forget"],'26':["verbal abuse","celebrated my birthday"],
'27':["could become much more serious","helplessness and injustice"],'28':["There's one rule","80%","always smile, whatever"],'29':["world outside the shell","unfading city lights"],'30.5':["You can! Run!","looked so at peace"],
'30':["hadn't had before","wasn't in love"],'31':["nowhere to go in particular","Happy birthday."]}
for ch,qs in Q.items():
    print('##',ch)
    for q in qs:
        r=find(q)
        if not r: print('   ??',q)
        for c,m,t,k in r[:3]: print('  ',c,m,'|',t[:150],'|',k[:120] if k else k)
