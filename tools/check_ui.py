"""OquSpace интерфейсінің нақты сервермен жұмысын тексеру."""
import json
import os
import uuid
from pathlib import Path
import requests
from streamlit.testing.v1 import AppTest

os.environ.setdefault('BACKEND_URL','http://127.0.0.1:8010')
base=os.environ['BACKEND_URL']
checks=[]

def record(name, condition):
    assert condition, name
    checks.append({'check':name,'result':'passed'})

def find(items,label):
    return next(item for item in items if item.label==label)

credentials={'username':'ui_'+uuid.uuid4().hex[:12], 'password':uuid.uuid4().hex+'A9'}
assert requests.post(base+'/auth/register',json=credentials,timeout=15).status_code==201
token=requests.post(base+'/auth/login',json=credentials,timeout=15).json()['access_token']
http=requests.Session()
http.headers['Authorization']='Bearer '+token
at=AppTest.from_file(str(Path(__file__).resolve().parents[1]/'app/frontend/ui.py'),default_timeout=25)
at.session_state['access_token']=token
at.session_state['username']=credentials['username']
at.run()
record('Басты бет қатесіз ашылады',not at.exception)
find(at.radio,'Мәзір').set_value('Тапсырмалар').run()
record('Тапсырмалар бөлімі ашылады',not at.exception)
name='Сынақ '+uuid.uuid4().hex[:8]
find(at.text_input,'Тапсырма атауы *').set_value(name)
find(at.button,'Тапсырманы қосу').click().run()
rows=http.get(base+'/tasks',params={'search':name},timeout=10).json()
record('Қосу пішіні жаңа тапсырма жасайды',len(rows)==1)
task_id=rows[0]['id']
try:
    find(at.text_input,'Атауы бойынша іздеу').set_value(name).run()
    record('Іздеу бір тапсырманы табады',any('Табылған тапсырмалар: 1' in c.value for c in at.caption))
    find(at.selectbox,'Тапсырманы таңдаңыз').set_value(task_id).run()
    [x for x in at.text_input if x.label=='Тапсырма атауы *'][1].set_value(name+' өзгертілді')
    find(at.button,'Өзгерістерді сақтау').click().run()
    record('Өзгерту пішіні мәліметті сақтайды',http.get(f'{base}/tasks/{task_id}',timeout=10).json()['title']==name+' өзгертілді')
    find(at.button,'Аяқталды деп белгілеу').click().run()
    record('Аяқтау батырмасы күйді өзгертеді',http.get(f'{base}/tasks/{task_id}',timeout=10).json()['status']=='done')
    find(at.radio,'Мәзір').set_value('Апталық жоспар').run()
    record('Апталық жоспар ашылады',not at.exception)
    find(at.radio,'Мәзір').set_value('Оқу журналы').run()
    find(at.selectbox,'Оқыған тапсырма').set_value(task_id)
    find(at.text_input,'Не істедім?').set_value('Интерфейсті тексердім')
    find(at.button,'Оқу уақытын сақтау').click().run()
    record('Оқу журналы уақытты сақтайды',any(x['task_id']==task_id for x in http.get(base+'/study-sessions',timeout=10).json()))
    for page in ['Пәндер','Нәтижелер','Жоба туралы']:
        find(at.radio,'Мәзір').set_value(page).run()
        record(page+' бөлімі ашылады',not at.exception)
    find(at.radio,'Мәзір').set_value('Тапсырмалар').run()
    find(at.radio,'Көрсету түрі').set_value('Кесте').run()
    record('Кесте және жүктеу батырмасы көрсетіледі',len(at.dataframe)>0 and len(at.get('download_button'))>0)
    find(at.selectbox,'Тапсырманы таңдаңыз').set_value(task_id).run()
    find(at.checkbox,'Тапсырманы және оның оқу жазбаларын жою').check().run()
    find(at.button,'Тапсырманы жою').click().run()
    record('Жою пішіні тапсырманы жояды',http.get(f'{base}/tasks/{task_id}',timeout=10).status_code==404)
    record('Барлық сценарий қатесіз аяқталды',not at.exception)
finally:
    http.delete(f'{base}/tasks/{task_id}',timeout=10)
Path('docs/verification-ui.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(checks,ensure_ascii=True,indent=2))
