"""Жеке жергілікті ортада HTTP және Locust өлшемдерін жинау."""
import csv
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile
import time

import psutil
import requests

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/evidence/week8'
OUT.mkdir(parents=True,exist_ok=True)
BASE='http://127.0.0.1:8012'


def write(name,value):
    (OUT/name).write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')


def http_checks():
    http=requests.Session()
    results=[]
    def record(name,response,expected):
        try: body=response.json()
        except ValueError: body=response.text
        results.append({'scenario':name,'expected':expected,'actual':response.status_code,
                        'response':body,'passed':response.status_code==expected})
        assert response.status_code==expected, name
    credentials={'username':'audit_'+secrets.token_hex(5),'password':secrets.token_urlsafe(18)+'A9'}
    record('Бос құпиясөз қабылданбайды',http.post(BASE+'/auth/register',json=credentials|{'password':''},timeout=15),422)
    record('Қате логин',http.post(BASE+'/auth/login',json=credentials,timeout=15),401)
    record('Қорғалған ресурсқа токенсіз кіру',http.get(BASE+'/auth/me',timeout=15),401)
    record('Студент тіркелгісін құру',http.post(BASE+'/auth/register',json=credentials,timeout=15),201)
    login=http.post(BASE+'/auth/login',json=credentials,timeout=15)
    assert login.status_code==200
    http.headers['Authorization']='Bearer '+login.json()['access_token']
    record('Студентке әкімші ресурсы жабық',http.get(BASE+'/auth/admin-summary',timeout=15),403)
    record('GET тізім',http.get(BASE+'/tasks',timeout=15),200)
    record('Бос нысан',http.post(BASE+'/tasks',json={},timeout=15),422)
    record('Қате JSON',http.post(BASE+'/tasks',data='{bad',headers={'Content-Type':'application/json'},timeout=15),400)
    payload={'title':'HTTP интеграциялық сынақ','subject_id':1,'type_id':1,'estimated_minutes':45}
    created=http.post(BASE+'/tasks',json=payload,timeout=15)
    record('POST тапсырма',created,201)
    key=created.json()['id']
    record('GET жеке тапсырма',http.get(f'{BASE}/tasks/{key}',timeout=15),200)
    record('PUT толық өзгерту',http.put(f'{BASE}/tasks/{key}',json=payload|{'title':'Жаңартылған сынақ'},timeout=15),200)
    record('PATCH күйін өзгерту',http.patch(f'{BASE}/tasks/{key}',json={'status':'done'},timeout=15),200)
    record('Оқу жазбасын қосу',http.post(f'{BASE}/tasks/{key}/sessions',json={'minutes':25},timeout=15),201)
    record('DELETE тапсырма',http.delete(f'{BASE}/tasks/{key}',timeout=15),204)
    record('Жойылған тапсырма',http.get(f'{BASE}/tasks/{key}',timeout=15),404)
    record('SQL мәтіні іздеу параметрі ретінде',http.get(BASE+'/tasks',params={'search':"' OR 1=1 --"},timeout=15),200)
    assert results[-1]['response']==[]
    record('Токенді жою',http.delete(BASE+'/auth/logout',timeout=15),204)
    record('Жойылған токен қабылданбайды',http.get(BASE+'/auth/me',timeout=15),401)
    write('http-results.json',results)
    print('HTTP checks:',len(results),flush=True)


def load_checks(server):
    measurements=[]
    for users,seconds in [(5,60),(20,120),(50,180),(100,180)]:
        prefix=OUT/f'load-{users}'
        command=[sys.executable,'-m','locust','-f','tests/locustfile.py','--headless','--host',BASE,
                 '-u',str(users),'-r',str(users),'--run-time',f'{seconds}s','--csv',str(prefix),'--csv-full-history',
                 '--html',str(prefix)+'.html','--only-summary']
        print(f'LOAD START {users} users / {seconds}s',flush=True)
        samples=[]
        with open(str(prefix)+'.log','w',encoding='utf-8') as log:
            worker=subprocess.Popen(command,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,
                                    env=os.environ|{'PYTHONUTF8':'1','PYTHONIOENCODING':'utf-8'})
            tracked={}
            while worker.poll() is None:
                root=psutil.Process(server.pid)
                processes=[root]+root.children(recursive=True)
                cpu=0;rss=0
                for process in processes:
                    try:
                        if process.pid not in tracked:
                            tracked[process.pid]=process
                            process.cpu_percent()
                        cpu+=tracked[process.pid].cpu_percent()
                        rss+=process.memory_info().rss
                    except psutil.NoSuchProcess:
                        continue
                samples.append({'time':time.time(),'cpu_one_core_percent':cpu,'rss_mb':rss/1024/1024})
                time.sleep(1)
        rows=list(csv.DictReader(open(str(prefix)+'_stats.csv',encoding='utf-8')))
        total=next(row for row in rows if row['Name']=='Aggregated')
        record={'users':users,'duration_seconds':seconds,'exit_code':worker.returncode,'stats':total,
                'cpu_average_one_core_percent':sum(x['cpu_one_core_percent'] for x in samples)/len(samples),
                'cpu_peak_one_core_percent':max(x['cpu_one_core_percent'] for x in samples),
                'rss_peak_mb':max(x['rss_mb'] for x in samples)}
        write(f'resources-{users}.json',samples)
        measurements.append(record)
        write('load-summary.json',measurements)
        print(f'LOAD END {users}: requests={total["Request Count"]}, failures={total["Failure Count"]}',flush=True)


if __name__=='__main__':
    with tempfile.TemporaryDirectory(prefix='week8-',dir=ROOT/'artifacts',ignore_cleanup_errors=True) as folder:
        env=os.environ.copy()
        env['DATABASE_URL']='sqlite:///'+str(Path(folder)/'test.db').replace('\\','/')
        env['PYTHONIOENCODING']='utf-8'
        with open(OUT/'server.log','w',encoding='utf-8') as log:
            server=subprocess.Popen([sys.executable,'-m','uvicorn','app.main:app','--host','127.0.0.1','--port','8012'],cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT)
            try:
                for attempt in range(60):
                    try:
                        if requests.get(BASE+'/',timeout=1).status_code==200: break
                    except requests.RequestException:
                        time.sleep(0.5)
                else: raise RuntimeError('Оқшауланған сервер іске қосылмады')
                http_checks()
                load_checks(server)
            finally:
                process=psutil.Process(server.pid)
                children=process.children(recursive=True)
                for child in children: child.terminate()
                psutil.wait_procs(children,timeout=10)
                server.terminate()
                server.wait(timeout=10)
