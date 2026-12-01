"""Есепке арналған сызбалар және өңделетін draw.io бастапқы файлдары."""
from pathlib import Path
import math
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/diagrams'
OUT.mkdir(parents=True,exist_ok=True)
FONT='C:/Windows/Fonts/arial.ttf'
BOLD='C:/Windows/Fonts/arialbd.ttf'


def diagram(name,title,nodes,edges,size=(1600,1050),foot=''):
    image=Image.new('RGB',size,'white')
    draw=ImageDraw.Draw(image)
    draw.text((45,28),title,font=ImageFont.truetype(BOLD,36),fill='#302365')
    mx=ET.Element('mxfile',host='app.diagrams.net')
    page=ET.SubElement(mx,'diagram',name=title)
    model=ET.SubElement(page,'mxGraphModel',dx='1600',dy='1050',grid='1',page='1',pageWidth='1600',pageHeight='1050')
    root=ET.SubElement(model,'root')
    ET.SubElement(root,'mxCell',id='0');ET.SubElement(root,'mxCell',id='1',parent='0')
    positions={}
    for key,x,y,w,h,label in nodes:
        positions[key]=(x,y,w,h)
        draw.rounded_rectangle((x,y,x+w,y+h),18,fill='#f0edfa',outline='#8b7eb1',width=3)
        cy=y+18
        for index,line in enumerate(label.split('\n')):
            font=ImageFont.truetype(BOLD if index==0 else FONT,27 if index==0 else 24)
            while draw.textlength(line,font=font)>w-36:
                font=ImageFont.truetype(BOLD if index==0 else FONT,font.size-1)
            draw.text((x+18,cy),line,font=font,fill='#34294e')
            cy+=36
        cell=ET.SubElement(root,'mxCell',id=key,value=label,style='rounded=1;whiteSpace=wrap;html=0;fillColor=#f0edfa;strokeColor=#8b7eb1;fontSize=20;',vertex='1',parent='1')
        ET.SubElement(cell,'mxGeometry',x=str(x),y=str(y),width=str(w),height=str(h),attrib={'as':'geometry'})
    for index,(source,target,label) in enumerate(edges):
        x,y,w,h=positions[source];tx,ty,tw,th=positions[target]
        if abs((tx+tw/2)-(x+w/2))>abs((ty+th/2)-(y+h/2)):
            start=(x+w,y+h/2) if tx>x else (x,y+h/2)
            end=(tx,ty+th/2) if tx>x else (tx+tw,ty+th/2)
        else:
            start=(x+w/2,y+h) if ty>y else (x+w/2,y)
            end=(tx+tw/2,ty) if ty>y else (tx+tw/2,ty+th)
        draw.line([start,end],fill='#70618f',width=4)
        angle=math.atan2(end[1]-start[1],end[0]-start[0])
        head=[end,(end[0]-18*math.cos(angle-.45),end[1]-18*math.sin(angle-.45)),(end[0]-18*math.cos(angle+.45),end[1]-18*math.sin(angle+.45))]
        draw.polygon(head,fill='#70618f')
        if label:
            mid=((start[0]+end[0])/2,(start[1]+end[1])/2)
            font=ImageFont.truetype(FONT,22)
            box=draw.textbbox((0,0),label,font=font)
            draw.rectangle((mid[0]-box[2]/2-5,mid[1]-32,mid[0]+box[2]/2+5,mid[1]-3),fill='white')
            draw.text((mid[0]-box[2]/2,mid[1]-32),label,font=font,fill='#554470')
        cell=ET.SubElement(root,'mxCell',id=f'e{index}',value=label,edge='1',source=source,target=target,parent='1',style='endArrow=block;html=0;fontSize=18;')
        ET.SubElement(cell,'mxGeometry',relative='1',attrib={'as':'geometry'})
    if foot: draw.text((45,size[1]-55),foot,font=ImageFont.truetype(FONT,23),fill='#655d70')
    image.save(OUT/f'{name}.png')
    ET.ElementTree(mx).write(OUT/f'{name}.drawio',encoding='utf-8',xml_declaration=True)


diagram('architecture','OquSpace: компоненттер архитектурасы',[
 ('browser',50,160,340,155,'Студент браузері\nБеттер мен пішіндер\nlocalhost:8510'),
 ('ui',610,160,360,155,'Streamlit интерфейсі\nui.py және requests\nКүй, мәзір, диаграмма'),
 ('api',1150,160,400,155,'FastAPI сервері\nМаршруттар және Depends\nJSON жауаптары'),
 ('auth',1150,460,400,190,'Кіру және қауіпсіздік\nArgon2 құпиясөз хэші\nТокен, мерзім, рөл\n401 / 403 тексерістері'),
 ('schema',610,460,360,190,'Pydantic сызбалары\nТүрлер мен шектеулер\nАртық өрістерге тыйым\n400 / 422 жауаптары'),
 ('db',610,810,360,150,'SQLModel және SQLite\nSession, commit, rollback\nТұтастық және байланыс')],
 [('browser','ui','HTTP / WebSocket'),('ui','api','HTTP / JSON'),('api','auth','Bearer'),('api','schema','енгізу'),('schema','db','ORM')],
 foot='Ашық оқу деректері; өзгерту тіркелген студентке, әкімші қорытындысы тек admin рөліне қолжетімді.')

diagram('er','OquSpace: дерекқордың ER сызбасы',[
 ('subject',40,120,390,210,'Subject — пән\nPK id: int\nname: str, UNIQUE\nteacher: str'),
 ('kind',40,480,390,175,'TaskType — жұмыс түрі\nPK id: int\nname: str, UNIQUE'),
 ('task',600,120,440,480,'Task — тапсырма\nPK id: int\ntitle, description: str\nFK subject_id → subject.id\nFK type_id → tasktype.id\ndue_date: date\npriority: int (1–3)\nestimated_minutes: int\nstatus: str'),
 ('study',1160,120,400,280,'StudySession — оқу жазбасы\nPK id: int\nFK task_id → task.id\nminutes: int\nstudied_on: date\nnote: str'),
 ('user',40,790,390,215,'User — тіркелгі\nPK id: int\nusername: UNIQUE\npassword_hash, role: str'),
 ('token',600,790,440,215,'AccessToken — сессия\nPK id: int\ntoken_hash: UNIQUE\nFK user_id → user.id\nexpires_at: int')],
 [('subject','task','1 : N'),('kind','task','1 : N'),('task','study','1 : N'),('user','token','1 : N')],size=(1600,1120),
 foot='Алғашқы төрт кесте — 1–7 апта. User және AccessToken — 8-аптадағы қауіпсіздік кеңейтімі.')

diagram('request-flow','Тапсырманы сақтау: сұраудың орындалу реті',[
 ('form',80,140,400,160,'1. Пішін толтырылады\nАтау, пән, күн, уақыт\n«Тапсырманы қосу»'),
 ('request',610,140,400,160,'2. HTTP сұрауы\nPOST /tasks\nJSON + Bearer токені'),
 ('auth',1120,140,400,160,'3. Токен тексеріледі\nХэш және жарамдылық\nҚате болса: 401'),
 ('validate',1120,480,400,180,'4. Деректер тексеріледі\nPydantic, сыртқы кілттер\nҚате JSON: 400\nҚате мән: 422'),
 ('save',610,480,400,180,'5. Транзакция\nadd → commit → refresh\nSQLite жазбаны сақтайды\nЖаңа id тағайындалады'),
 ('result',80,480,400,180,'6. Нәтиже\n201 және JSON нысаны\nИнтерфейс қайта оқиды\nКарточка пайда болады')],
 [('form','request','жіберу'),('request','auth','тексеру'),('auth','validate','рұқсат бар'),('validate','save','дұрыс дерек'),('save','result','201')],size=(1600,800),
 foot='Қате кезінде сәтті сақталды деген хабарлама көрсетілмейді; құпиясөз қате жауабына енгізілмейді.')

diagram('states','Тапсырма күйі және негізгі әрекеттер',[
 ('todo',80,170,380,190,'Жоспарда — todo\nЖаңа тапсырма\nМерзім мен басымдық\nӨзгертуге болады'),
 ('progress',610,170,380,190,'Орындалуда\nin_progress\nӨңдеу пішінінен таңдау\nОқу уақытын жазу'),
 ('done',1140,170,380,190,'Аяқталды — done\nАяқтау батырмасы\nНәтижеге есептеледі\nҚайта жоспарлауға болады'),
 ('delete',610,620,380,160,'Жою — DELETE\nПайдаланушы растайды\nОқу жазбалары да жойылады')],
 [('todo','progress','PATCH'),('progress','done','PATCH'),('done','delete','DELETE'),('todo','delete','DELETE')],size=(1600,900),
 foot='Пішінде кез келген үш күй таңдалады. «Қайта жоспарлау» done → todo ауысуын орындайды.')

diagram('deployment','Docker Compose: орналастыру сызбасы',[
 ('host',70,160,380,170,'Хосттағы браузер\nlocalhost:8501 — сайт\nlocalhost:8000/docs — API'),
 ('front',610,160,390,170,'frontend контейнері\nStreamlit, порт 8501\nDockerfile.frontend'),
 ('back',1160,160,390,170,'backend контейнері\nFastAPI, порт 8000\nDockerfile'),
 ('volume',1160,620,390,170,'oquspace_data томы\n/data/oquspace.db\nКонтейнерден бөлек сақталады'),
 ('health',610,620,390,170,'Дайындық тексерісі\nbackend: GET /\nfrontend: /_stcore/health')],
 [('host','front','8501:8501'),('front','back','backend:8000'),('back','volume','SQLite'),('health','front','healthcheck')],size=(1600,920),
 foot='Сервистер бір Compose желісінде. frontend backend дайын болғаннан кейін іске қосылады.')

diagram('quality','8-апта: сапаны тексеру тізбегі',[
 ('git',60,150,400,170,'GitHub push\nКод және тесттер\nЖеке сынақ тармағы'),
 ('pytest',600,150,400,170,'pytest\nAPI және қауіпсіздік\nТранзакция rollback'),
 ('bandit',1140,150,400,170,'Bandit талдауы\nҚауіпті код үлгілері\nНәтижені JSON-ға сақтау'),
 ('docker',1140,540,400,170,'Docker тексерісі\nЖинақтау және healthcheck\nИнтерфейстің толық сценарийі'),
 ('load',600,540,400,170,'Locust сынақтары\n5 / 20 / 50 / 100 студент\nЖауап уақыты, CPU, RAM'),
 ('report',60,540,400,170,'Нәтижелер мен есеп\nXML, JSON, CSV, график\nСкриншот және қорытынды')],
 [('git','pytest','CI'),('pytest','bandit','тест өтті'),('bandit','docker','талдау өтті'),('docker','report','дәлелдер'),('load','report','жергілікті өлшем')],size=(1600,850),
 foot='Жүктемелік сынақтар оқшауланған жергілікті серверде; автоматты жинақтау GitHub Actions ішінде.')
