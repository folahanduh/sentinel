"""The opening screen and the paper trading desk, with the stand-ins from standin.py.  python3 t16.py   (needs ffmpeg)
Every price and setup in here is made up for the TEST. Nothing in it comes from the real desk"""
import functools,json,math,time,datetime,standin
from standin import *
H=36e5;W={'15m':H/4,'1h':H,'4h':4*H};NOW=time.time()*1000
def price(c,t):k={'BTC':(100,11),'ETH':(20,7)}[c];x=t/H;return k[0]*(1+.05*math.sin(x/k[1]*2*math.pi)+.02*math.sin(x/3.1))
def bar(c,tf,t):
    w=W[tf];p=[price(c,t+w*i/8) for i in range(9)];return[int(t),p[0],max(p)*1.001,min(p)*.999,p[-1],1000+500*math.sin(t/H)]
def bars(c,tf,n):w=W[tf];e=NOW//w*w;return[bar(c,tf,e-w*i) for i in range(n,-1,-1)]
FEEDJS="window.TOOLS_=1;window.FEED=i=>{const b=(window.TESTBARS[i.instrument_name.replace('USD-PERP','')]||{})[i.timeframe]||[];return{data:b.slice(-50).reverse().map(x=>({timestamp:new Date(x[0]).toISOString(),open:''+x[1],high:''+x[2],low:''+x[3],close:''+x[4],volume:''+x[5]}))}};window.TESTBARS="+json.dumps({c:{tf:bars(c,tf,60) for tf in W} for c in('BTC','ETH')})
day=lambda n:(datetime.date.today()-datetime.timedelta(days=n)).isoformat()
stock={'sym':'SPY','name':'TEST fund','kind':'stock','at':day(0),'series':[],'news':[],'px':{'src':'TEST','at':day(0),'wAt':day(0),'d':[{'t':day(i),'o':50,'h':51,'l':49,'c':50+(9-i)*.5,'v':1} for i in range(9,0,-1)],'w':[{'t':day(7*i+1),'o':50,'h':51,'l':49,'c':50,'v':1} for i in range(90,-1,-1)]}}
SET={'at':day(0),'from':day(500),'to':day(20),'ninety':{'tried':3,'lost':2},'stocks':[{'sym':'SPY','name':'TEST fund','fund':1}],'L':[
 {'id':'t1','name':'TEST push','kind':'Swing trade','say':'TEST setup, for the test only.','type':'momentum','tf':'1h','x':1,'n':2,'target':1,'stop':2,'hold':12,'coins':['BTC','ETH'],'mode':'money','past':{'n':1234,'won':617,'end':950,'drop':.2}},
 {'id':'t2','name':'TEST fade','kind':'Day trade','say':'TEST setup, followed only.','type':'fade','tf':'1h','x':.8,'n':0,'target':1,'stop':2,'hold':12,'coins':['BTC'],'mode':'watch'}]}
STATE={'v':1,'start':int(NOW-4*24*H),'bal':1000,'n':0,'won':0,'last':[],'at':{},'open':[],'hold':{},'ask':{'SPY':{'buy':1,'at':int(NOW-3.5*24*H),'name':'TEST fund'}},'week':{'SPY':day(1)},'watched':[],'score':{},'mode':{},'skips':0,'learn':[],'gaps':[],'curve':[{'d':day(4),'v':1000}],'seen':int(NOW-4*24*H)}
MIND={'mind/j1':{'at':day(0)+'T05:40:00Z','q':'Does the TEST hold?','why':'TEST','found':'The TEST held 6 times in 10. There is a second sentence with more in it.','conf':60,'changed':'He would now say 61%.','next':'Whether it holds twice.','src':[]}}
CALLS={'calls/c1':{'q':'TEST','claim':'The TEST fund closes above $50.00 on 31 December 2099.','p':61,'by':day(-5),'at':day(1),'out':None,'auto':{'sym':'SPY','op':'>','v':50,'on':day(-5)}},'calls/c2':{'q':'TEST','claim':'TEST was right.','p':70,'by':day(3),'at':day(9),'out':1}}
DESK={'desk/setups':SET,'desk/state':STATE,**{'candles/'+c:{'sym':c,'at':int(NOW-9*H),'j':json.dumps({tf:bars(c,tf,300)[:-9] for tf in W})} for c in('BTC','ETH')}}
BASE={**MIND,**CALLS,'assets/SPY':{'sym':'SPY','at':day(0),'j':json.dumps(stock)}}
with sync_playwright() as p:
    b=browser(p);page=lambda mode='good',size=(1440,900),kept=None:standin.page(b,mode,size,{**BASE,**(kept or {})},FEEDJS)
    said=lambda g:' '.join(g.evaluate("LOG.filter(x=>x.t=='creative_generate_speech').map(x=>x.i.prompt)")+[x['t'] for x in g.evaluate('SAID')]);candles=lambda g:g.evaluate("LOG.filter(x=>x.t=='get_candlestick').length")

    g=page();g.wait_for_selector('.br');t=g.inner_text('.br');ok('opens on what he found','This morning he asked: does the TEST hold?' in t and 'The TEST held 6 times in 10.' in t and 'He would now say 61%.' in t)
    ok('his record is counted','1 of 1 right so far, 1 open' in t and '61%' in t and 'In 5 days' in t,t[-260:]);ok('a level is compared with the last close','above that' in t);ok('no trading desk, no Trading button',not g.is_visible('#n-desk') and candles(g)==0)
    g.click('text=Read it all');ok('Read it all opens Learning',g.get_attribute('#n-rec','aria-pressed')=='true');g.click('#n-talk')
    g.click('text=Hear it');g.wait_for_function("LOG.some(x=>/The TEST held 6 times in 10/.test(x.i.prompt||''))||SAID.some(x=>/The TEST held/.test(x.t))");g.wait_for_function("LOG.some(x=>/61/.test(x.i.prompt||''))||SAID.some(x=>/61/.test(x.t))");ok('Hear it speaks the finding','He would now say 61 percent' in said(g) or 'He would now say 61%' in said(g),said(g)[:200])
    g.click('text=Ask him about it');g.wait_for_function('window.PROMPT');ok('Ask him about it asks him','The TEST held 6 times in 10.' in g.evaluate("JSON.stringify(LASTQ)"));ok('no page errors',not g.errs,g.errs)

    g=page(kept=DESK);g.wait_for_function("VOICE['desk/state']");g.wait_for_timeout(600);s=g.evaluate("VOICE['desk/state']");T=g.evaluate("Object.entries(VOICE).filter(([k])=>k.startsWith('trades/')).map(x=>x[1])")
    ok('Trading button appears',g.is_visible('#n-desk'));ok('he catches up by himself',s['n']>3 and s['seen']>NOW-6e4,s['n']);ok('every closed trade is kept once',len(T)==s['n'] and len({x['id'] for x in T})==s['n'],(len(T),s['n']))
    ok('the balance is the sum of the trades',abs(s['bal']-1000-sum(x['pnl'] for x in T))<1e-6,s['bal']);ok('wins are counted right',s['won']==sum(x['r']>0 for x in T));ok('followed trades never touch the money',all(x['s']!='t2' for x in T) and any(x['s']=='t2' for x in s['watched']))
    ok('the fund is bought once, at a real close',abs(s['hold']['SPY']['size']/s['bal']-.15)<1e-9 and any(abs(s['hold']['SPY']['e']-b['c']*1.0015)<1e-9 for b in stock['px']['d']) and not s['ask'],s['hold']);ok('only price requests were made',set(map(tuple,g.evaluate("LOG.map(x=>[x.s,x.t])")))=={('Crypto.com','get_candlestick')})
    g.click('#n-desk');g.wait_for_selector('.dkc svg rect');t=g.inner_text('.dk');worth=g.evaluate("(()=>{const s=VOICE['desk/state'],px={};for(const c of['BTC','ETH'])px[c]=TESTBARS[c]['1h'].at(-1)[4];px.SPY=54;return Desk.worth(s,px)})()")
    ok('says it is paper money','Paper money.' in t);ok('the big number is the real sum',f'${worth:,.2f}' in t,(worth,t[:40]));ok('all the parts are there',all(x in t for x in('Towards 90% wins','Portfolio','Closed trades','His setups','What the desk has taught him','Long-term holding','Cash')))
    ok('a past record says what it is','Tested on 1,234 trades with real prices' in g.evaluate("document.querySelector('.dk').textContent") and '$950' in g.evaluate("document.querySelector('.dk').textContent"));ok('closed trades are a table',g.locator('.dkw tbody tr').count()==min(60,s['n']))
    a=g.inner_text('.dkr');g.focus('.dkc svg');g.keyboard.press('ArrowLeft');g.keyboard.press('ArrowLeft');ok('arrow keys read the candles',g.inner_text('.dkr')!=a and 'Now,' not in g.inner_text('.dkr'));ok('the chart has a spoken label','last ' in g.get_attribute('.dkc svg','aria-label'))
    n=candles(g);g.click('text=15 min');g.wait_for_timeout(900);ok('changing the time frame gets its prices',g.evaluate("LOG.some(x=>x.t=='get_candlestick'&&x.i.timeframe=='15m')") and g.get_attribute('.dks button:text("15 min")','aria-pressed')=='true')
    before=g.evaluate("JSON.stringify([VOICE['desk/state'].n,VOICE['desk/state'].bal])");g.wait_for_timeout(6000);ok('nothing is traded twice',g.evaluate("JSON.stringify([VOICE['desk/state'].n,VOICE['desk/state'].bal])")==before)
    ok('nothing is wider than the panel',g.evaluate("(b=>b.scrollWidth<=b.clientWidth)(document.getElementById('body2'))"));g.screenshot(path='b-desk.png')
    g.click('text=Hear his report');g.wait_for_function("LOG.some(x=>/paper desk is worth/.test(x.i.prompt||''))||SAID.some(x=>/paper desk is worth/.test(x.t))");ok('Hear his report speaks it',True)
    g.click('.dks >> text=Real money');t=g.inner_text('.dk');ok('real money is locked','Real money is locked' in t and 'Not available' in t and 'Not given' in t);ok('nowhere to type a key',g.locator('.dk input,.dk textarea').count()==0);g.click('.dks >> text=Paper')
    g.click('text=Ask him about it');g.wait_for_function('window.PROMPT&&window.OPTS');d=g.evaluate("(async()=>{const t=(OPTS.tools||[]).find(x=>x.name=='trading_desk');return t?await t.execute({}):null})()");d=json.dumps(d) if not isinstance(d,str) else d
    ok('he can look at his own desk',d and 'Paper money only' in d and 'win_rate_goal_percent' in d,(d or '')[:120]);ok('no page errors here either',not g.errs,g.errs)

    g=page(kept={**DESK,'mind/state':{'at':day(0),'killed':True,'empty':False}});g.wait_for_timeout(7000);ok('shut down means no trading',candles(g)==0 and not g.evaluate("'desk/state' in VOICE"));g.click('#n-desk',force=True) if g.is_visible('#n-desk') else None;ok('and he stays off',candles(g)==0)
    g=page('refused',kept=DESK);g.wait_for_timeout(7000);g.click('#n-desk');t=g.inner_text('.dk');ok('without Crypto.com he says so','cannot reach Crypto.com' in t,t[:200]);n=g.evaluate('NO');g.wait_for_timeout(6500);ok('he asks once, then waits for you',n<=6 and g.evaluate('NO')==n,(n,g.evaluate('NO')));g.click('text=Try again');g.wait_for_timeout(900);ok('Try again asks again',g.evaluate('NO')>n);ok('and acts only on prices he has stored',all(x<=NOW-8*H for x in g.evaluate("Object.entries(VOICE).filter(([k])=>k.startsWith('trades/')).map(x=>x[1].end)")))
    for what,over in(('an order waits for the next close',{'desk/state':{**STATE,'ask':{'SPY':{'buy':1,'at':int(NOW),'name':'TEST fund'}}}}),('older prices are missing',{'desk/setups':{**SET,'L':[{**SET['L'][0],'tf':'15m'}]},'desk/state':{**STATE,'start':int(NOW-30*H),'ask':{}},**{'candles/'+c:{'sym':c,'at':int(NOW-40*H),'j':json.dumps({'15m':bars(c,'15m',460)[:-160]})} for c in('BTC','ETH')}})):
        g=page(kept={**DESK,**over});g.wait_for_function("VOICE['desk/state']");g.wait_for_timeout(1500);w=g.evaluate("VOICE['desk/state'].seen")
        g.evaluate("(n=>{Date.now=()=>n()+61e3})(Date.now.bind(Date))");g.wait_for_timeout(6500)
        ok('while '+what+' he leaves the account alone',g.evaluate("VOICE['desk/state'].seen")==w,(w,g.evaluate("VOICE['desk/state'].seen")));ok('and no page errors',not g.errs,g.errs)
    late=[[day(i),50+(9-i)*.5] for i in range(9,0,-1)]+[[day(0),55.25]]
    g=page(kept={**DESK,'mind/j1':{**MIND['mind/j1'],'at':day(0)+'T13:20:00Z'},'candles/SPY':{'sym':'SPY','at':int(NOW),'j':json.dumps({'w':late,'d':late})}});g.wait_for_function("/closed at/.test(document.querySelector('.br')?.innerText)");g.wait_for_timeout(1500);t=g.inner_text('.br')
    ok('a level is compared with the newest close he has','It closed at $55.25' in t and '$5.25 above that' in t,t[-300:]);ok('the time of day is right','This afternoon he asked: does the TEST hold?' in t,t[:80])
    g=page(size=(390,844),kept=DESK);g.wait_for_function("VOICE['desk/state']");g.wait_for_timeout(500);ok('the paper desk line is readable on a phone',g.evaluate("(p=>p.offsetHeight<30&&p.offsetWidth>200)(document.querySelector('.pd p'))"));g.click('#n-desk');g.wait_for_selector('.dkc svg rect');ok('fits a phone',g.evaluate("document.documentElement.scrollWidth<=innerWidth&&(b=>b.scrollWidth<=b.clientWidth)(document.getElementById('body2'))"))
    ok('the table turns into cards',g.evaluate("getComputedStyle(document.querySelector('.dkw thead')).display")=='none');ok('buttons are big enough to press',g.evaluate("[...document.querySelectorAll('.dk button')].filter(e=>e.offsetParent).every(e=>e.offsetHeight>=36)"));g.screenshot(path='b-desk-phone.png');ok('no page errors on the phone',not g.errs,g.errs)
done()
