import os
v0=open('v0.html').read();b=open('build.py').read();pg=open('page.html').read()
logic=v0[v0.index("const NAMES="):v0.index("const LABEL=")].replace("fast:false};","fast:false,msgs:[]};",1).replace("core?.pulse()","rob?.pulse()").replace("core?.skills(S.skills.length)","rob?.scan()").replace("let timer,pick=-1,core;","let timer,pick=-1;")
bot=b[b.index("bot=r'''")+8:];bot=bot[:bot.index("'''")]
chat=bot[bot.index("const cap=n=>"):bot.index("const tog=")]
chat=chat.replace("core?.nod()","rob?.nod()").replace("voiceOn=v&&!!tts;","voiceOn=v&&!!tts;").replace("tts?.stop();calls()}","tts?.stop();draw()}").replace("'Live web on':'Live web off'","'Web on':'Web off'").replace("setAttribute('aria-pressed',webOn)}","setAttribute('aria-pressed',webOn);draw()}")
chat=chat.replace("talking=state=='speaking'?1:0","setTalk(state=='speaking'?1:0)").replace("talking=1","setTalk(1)").replace("talking=0","setTalk(0)")
import re
chat=re.sub(r"\$\('asks'\)\.onclick=.*?\};\n","",chat,flags=re.S)
chat="const setTalk=v=>{talking=v;rob?.talk(v)};\n"+chat
st=bot[bot.index("function start(d){"):]
st=re.sub(r" try\{core=make.*?\n","",st);st=re.sub(r" const hit=.*?\n"," $('bars2').innerHTML=[...Array(50)].map((_,i)=>`<i class=\"${(i*37%50)<29?'y':''}\" style=\"height:${35+(i*53%61)}%\"></i>`).join('');\n",st);st=st.replace("chat();draw();loop();","chat();draw();loop();load();")
tail=v0[v0.index("$('ok').onclick"):v0.index("$('skills').onclick")].replace("core?.pulse()","rob?.pulse()").replace("S.mode='killed';S.think=","S.mode='killed';ctl?.abort();tts?.stop();dic?.stop().catch(()=>{});setTalk(0);S.think=",1)
pg=pg.replace("/*LOGIC*/",logic).replace("/*CHAT*/",chat).replace("/*TAIL*/",tail+st).replace("/*SIZE*/0",str(os.path.getsize('body.json')))
assert 'core?.' not in pg and 'calls()' not in pg
open('../app/index.html','w').write(pg)
