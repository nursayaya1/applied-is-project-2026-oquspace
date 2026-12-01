from pathlib import Path
import json
import textwrap
from PIL import Image
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'reports'
OUT.mkdir(exist_ok=True)
REPO='https://github.com/nursayaya1/applied-is-project-2026-oquspace'
SHOTS=ROOT/'docs/screenshots/oquspace'
EVIDENCE=ROOT/'docs/evidence/week8'


def new_doc(number):
    doc=Document()
    sec=doc.sections[0]
    sec.page_width=Cm(21); sec.page_height=Cm(29.7)
    sec.top_margin=Cm(1.8);sec.bottom_margin=Cm(1.8)
    sec.left_margin=Cm(2);sec.right_margin=Cm(2)
    for name in ['Normal','Title','Heading 1','Heading 2','Caption']:
        style=doc.styles[name]
        style.font.name='Times New Roman'
        style.font.size=Pt(12 if name=='Normal' else 18 if name=='Title' else 14 if name.startswith('Heading') else 10)
        style.font.color.rgb=RGBColor(0,0,0)
        style.paragraph_format.space_after=Pt(6)
    for border in list(doc.styles.element.iter(qn('w:pBdr'))):border.getparent().remove(border)
    doc.styles['Normal'].paragraph_format.line_spacing=1.08
    doc.core_properties.author='Нұрсая Жұматай'
    doc.core_properties.title=f'OquSpace, {number}-зертханалық жұмыс'
    sec.header.paragraphs[0].text=f'OquSpace. {number}-зертханалық жұмыс'
    sec.header.paragraphs[0].style='Caption'
    p=sec.footer.paragraphs[0];p.alignment=1
    field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');p._p.append(field)
    return doc


def paragraph(doc,text):doc.add_paragraph(text)
def heading(doc,text):doc.add_heading(text,level=1)
def page(doc,title):doc.add_page_break();heading(doc,title)


def table(doc,rows,widths=None):
    t=doc.add_table(rows=0,cols=len(rows[0]));t.autofit=False
    widths=widths or [17/len(rows[0])]*len(rows[0])
    for col,width in zip(t.columns,widths):col.width=Cm(width)
    for i,row in enumerate(rows):
        cells=t.add_row().cells
        for cell,width,value in zip(cells,widths,row):
            cell.width=Cm(width)
            cell.text=str(value)
            for p in cell.paragraphs:
                p.paragraph_format.space_after=Pt(4)
                p.paragraph_format.space_before=Pt(3)
                for run in p.runs:run.font.size=Pt(10.5);run.bold=(i==0)
            properties=cell._tc.get_or_add_tcPr()
            shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'ECE9F4' if i==0 else 'FFFFFF');properties.append(shade)
            borders=OxmlElement('w:tcBorders')
            for edge in ['top','left','bottom','right']:
                node=OxmlElement('w:'+edge);node.set(qn('w:val'),'single');node.set(qn('w:sz'),'4');node.set(qn('w:color'),'D9D9D9');borders.append(node)
            properties.append(borders)
        trpr=t.rows[-1]._tr.get_or_add_trPr()
        no_split=OxmlElement('w:cantSplit');trpr.append(no_split)
        if i==0:
            repeat=OxmlElement('w:tblHeader');trpr.append(repeat)
    doc.add_paragraph().paragraph_format.space_after=Pt(1)


def picture(doc,path,caption,height=8.8):
    path=Path(path)
    if not path.exists():raise FileNotFoundError(path)
    with Image.open(path) as im:width=min(17,height*im.width/im.height)
    p=doc.add_paragraph();p.paragraph_format.keep_with_next=True
    p.add_run().add_picture(str(path),width=Cm(width))
    p=doc.add_paragraph(caption,style='Caption')
    p.paragraph_format.keep_with_next=False


def code(doc,text):
    p=doc.add_paragraph();p.paragraph_format.line_spacing=1
    p.paragraph_format.space_after=Pt(5)
    lines=[]
    for line in text.splitlines():
        lines.extend(textwrap.wrap(line,width=86,replace_whitespace=False,drop_whitespace=False) or [''])
    run=p.add_run('\n'.join(lines));run.font.name='Consolas';run.font.size=Pt(8.5)


def excerpt(data):
    source=(ROOT/data['code_file']).read_text(encoding='utf-8')
    start=source.index(data['code_start']);end=source.index(data['code_end'],start)+len(data['code_end'])
    return source[start:end]


def make_week(number,data):
    doc=new_doc(number)
    doc.add_paragraph(f'{number}-зертханалық жұмыс',style='Title')
    heading(doc,data['title'])
    paragraph(doc,'OquSpace — студенттің оқу көмекшісі\nОрындаған: Нұрсая Жұматай\nТобы: ИС 24 а1\nПәні: Ақпараттық жүйелердің қолданбалы бағдарламалық қамтылымы\n2026 жыл')
    doc.add_heading('1. Мақсаты және пәндік аймақ',level=2)
    paragraph(doc,data['goal']);paragraph(doc,data['intro'])
    doc.add_heading('2. Негізгі ұғымдар мен талаптар',level=2)
    paragraph(doc,data['theory']);table(doc,data['table'],[5,12])
    page(doc,'3. Жобалық шешім және орындалуы')
    picture(doc,ROOT/f'docs/diagrams/{data["diagram"]}.png',f'{number}.1-сурет. Жұмысқа қатысты жүйе сызбасы',height=8)
    for i,step in enumerate(data['steps'],1):paragraph(doc,f'{i}. {step}')
    doc.add_heading('Кодпен байланысы',level=2)
    paragraph(doc,data['code_file'])
    code(doc,excerpt(data))
    page(doc,'4. Нақты нәтиже және тексеру')
    picture(doc,SHOTS/f'{data["image"]}.jpg',f'{number}.2-сурет. Жұмыс істейтін жобадан алынған нақты скриншот',height=9)
    paragraph(doc,data['analysis'])
    table(doc,data['evidence'],[6,11])
    doc.add_heading('Қайталап тексеру тәртібі',level=2)
    paragraph(doc,'Мен серверді іске қосып, сайттан тиісті бөлімді аштым. Бір әрекетті орындағаннан кейін нәтижені қайта оқу арқылы тексердім. Қате енгізуде жазбаның сақталмағанын, ал сәтті әрекетте жаңа мәннің көрінгенін бақыладым.')
    page(doc,'5. Бақылау сұрақтары және қорытынды')
    for i,(q,a) in enumerate(data['qa'],1):
        p=doc.add_paragraph();p.add_run(f'{i}. {q} ').bold=True;p.add_run(a)
    doc.add_heading('Қорытынды',level=2);paragraph(doc,data['conclusion'])
    doc.add_heading('Қорғауда көрсететін материалдар',level=2)
    paragraph(doc,f'Мен {data["code_file"]} файлын, осы есептегі сызбаны және нақты нәтиже скриншотын көрсетемін. Код үзіндісіндегі әрекеттердің қандай дерек алатынын және қандай нәтиже қайтаратынын түсіндіремін.')
    table(doc,[['Материал','Орналасуы'],['Код пен тарих','GitHub репозиторийі, main тармағы'],['Сызбалар','docs/diagrams: PNG және өңделетін draw.io'],['Тексеру нәтижелері','docs/evidence/week8 және docs/verification-ui.json']],[5,12])
    paragraph(doc,'Жұмыс нұсқасы туралы: 1–7 аптаның негізгі мүмкіндіктері бір жобада сақталған. 8-аптада кіретін пайдаланушыны тексеру қосылды. Қазіргі интерфейстен жазба өзгерту үшін жүйеге кіру қажет. Кодты дайындау мен талдауда Codex көмекшісін пайдаланып, нәтижелерін тесттер арқылы тексердім.')
    paragraph(doc,'Репозиторий: '+REPO)
    doc.save(OUT/f'OquSpace_ZhJ_{number:02d}.docx')


def make_week8():
    doc=new_doc(8)
    http=json.loads((EVIDENCE/'http-results.json').read_text(encoding='utf-8'))
    load=json.loads((EVIDENCE/'load-summary.json').read_text(encoding='utf-8'))
    ci=json.loads((EVIDENCE/'ci-runs.json').read_text(encoding='utf-8-sig'))
    doc.add_paragraph('8-зертханалық жұмыс',style='Title')
    heading(doc,'OquSpace жүйесін кешенді тексеру')
    paragraph(doc,'Архитектура, интеграция, жүктеме, қауіпсіздік және автоматты сапа бақылауы')
    paragraph(doc,'Орындаған: Нұрсая Жұматай\nТобы: ИС 24 а1\nПәні: Ақпараттық жүйелердің қолданбалы бағдарламалық қамтылымы\nОрындау күні: 2026 жылғы 1 желтоқсан')
    doc.add_heading('Мақсаты',level=2)
    paragraph(doc,'Мен 7-аптадағы OquSpace жобасының компоненттері бірге дұрыс жұмыс істейтінін тексердім. Жүйеге кіру мен рөл тексерісін қосып, API, дерекқор, интерфейс және жүктеме нәтижелерін нақты өлшемдермен бағаладым.')
    table(doc,[['Бағыт','Орындалған жұмыс'],['Архитектура','6 сызба, компоненттер мен қате жағдайлары'],['Интеграция','Нақты HTTP арқылы 18 тексеріс'],['Автоматты тексеру','44 pytest тесті және 14 интерфейс тексерісі'],['Жүктеме','5, 20, 50, 100 пайдаланушы; 1, 2, 3, 3 минут'],['Қауіпсіздік','Argon2, токен хэші, рөлдер, Bandit'],['CI','Сәтті, әдейі сәтсіз және түзетілген іске қосылулар']],[5,12])
    doc.add_heading('Қолданылған құралдар',level=2)
    paragraph(doc,'Python 3.12, FastAPI, SQLModel, SQLite, Streamlit, requests, pytest, Locust, psutil, Bandit және GitHub Actions қолдандым. Негізгі сайт 8010/8510 порттарында, ал HTTP және жүктеме сынағы бөлек 8012 портында жұмыс істеді. Тест дерекқоры негізгі оқу жинағынан оқшауланды.')
    paragraph(doc,'Есептің бөлімдері: архитектура; дерекқор; HTTP нәтижелері; қауіпсіздік; жүктеме әдісі; графиктер; автоматты тесттер; CI; қателер; бақылау сұрақтары мен қорытынды.')
    page(doc,'1. Архитектура және ықтимал қателер')
    picture(doc,ROOT/'docs/diagrams/architecture.png','8.1-сурет. Компоненттер және деректер алмасуы',height=8.4)
    table(doc,[['Компонент','Екі ықтимал қате','Тексеру'],['Streamlit','Сервер өшірулі; пішін бос','AppTest, қате хабарламасы'],['FastAPI','Жоқ id; бұзылған JSON','404 және 400'],['SQLite','Сыртқы кілт жоқ; NOT NULL бұзылды','422, rollback'],['Аутентификация','Қате құпиясөз; токен мерзімі өтті','401'],['Авторизация','Токен жоқ; student әкімшіге кіреді','401 / 403'],['Қауіпсіздік','Құпия мән жауапқа шығады; HTML енгізіледі','Тазартылған қате, escape']],[3.4,8,5.6])
    paragraph(doc,'Мен интерфейс–API, API–дерекқор және токен–пайдаланушы–рөл тізбектерін интеграциялық тестілеу нүктелері ретінде белгіледім. Тек жеке функцияны тексеру бұл байланыстардың дұрыс екенін толық дәлелдемейді.')
    paragraph(doc,'Оқу көрсетілімі ортақ кеңістік ретінде жасалған: GET мәліметтері ашық, ал өзгерту үшін студент тіркелгісі қажет. Әкімші қорытындысына тек admin рөлі кіре алады. Пайдаланушылардың жеке тапсырмаларын оқшаулау қазіргі нұсқада жоқ.')
    page(doc,'2. Дерекқор және транзакция тұтастығы')
    picture(doc,ROOT/'docs/diagrams/er.png','8.2-сурет. Алты кестенің байланысы',height=9)
    paragraph(doc,'User кестесінде құпиясөздің өзі емес, Argon2 хэші сақталады. AccessToken кестесінде токеннің SHA-256 хэші, пайдаланушы нөмірі және жарамдылық уақыты бар. Негізгі төрт оқу кестесінің байланыстары сақталды.')
    code(doc,"session.add(Subject(name='Сақталмауы тиіс пән'))\nsession.flush()\nsession.add(Subject(name=None))\nwith pytest.raises(IntegrityError):\n    session.commit()\nsession.rollback()\nassert [x.name for x in session.exec(select(Subject))] == ['Бастапқы пән']")
    paragraph(doc,'Мен бір транзакцияда дұрыс жазбаны енгізіп, содан кейін міндетті name өрісіне None жібердім. commit кезінде IntegrityError шықты. rollback орындалғаннан кейін сол транзакциядағы дұрыс жазба да сақталмады, тек бастапқы пән қалды. Бұл атомарлықты тексереді.')
    table(doc,[['Әрекет','Нәтиже'],['INSERT / SELECT / UPDATE / DELETE','API және тесттер арқылы тексерілді'],['Әдейі NOT NULL бұзу','IntegrityError'],['Rollback кейінгі кесте','Тек бастапқы жазба сақталды']],[7,10])
    page(doc,'3. Нақты HTTP интеграциялық нәтижелері')
    table(doc,[['№','Сценарий','Күтілді','Алынды']]+[[i+1,r['scenario'],r['expected'],r['actual']] for i,r in enumerate(http)],[0.8,12.2,2,2])
    paragraph(doc,'18 сценарийдің бәрі күтілген күй кодын қайтарды. Әр жауаптың толық мазмұны docs/evidence/week8/http-results.json ішінде сақталған. Кіру токені мен құпиясөз бұл файлға жазылмайды.')
    code(doc,'POST /tasks\n{"title":"HTTP интеграциялық сынақ", "subject_id":1,\n "type_id":1, "estimated_minutes":45}\n\nPOST → 201; GET → 200; PUT → 200; PATCH → 200;\nDELETE → 204; қайталанған GET → 404')
    paragraph(doc,'PUT толық алмастыру маршрутын 8-аптада қостым. PATCH ішінара өзгерту үшін сақталды. Дұрыс JSON ішіндегі қате мән 422, ал синтаксисі бұзылған JSON 400 қайтарады. Сондықтан 400 мен 422 бір қате түрі ретінде араластырылмайды.')
    page(doc,'4. Қауіпсіздік сценарийлері және қорғаныс')
    table(doc,[['Сценарий','Нәтиже'],['Бос немесе әлсіз құпиясөз','422, тіркелгі жасалмайды'],['Қате логин немесе құпиясөз','401, бірдей жалпы хабарлама'],['Токенсіз жазу сұрауы','401'],['Қате, мерзімі өткен немесе жойылған токен','401'],['Студенттің әкімші ресурсына кіруі','403'],['Тіркелу кезінде role=admin жіберу','422, артық өріс қабылданбайды'],['Әкімші рөлімен қорытынды алу','200, тест ортасында тексерілді'],['Қате жауабындағы құпия мән','Бастапқы input өрісі шығарылмайды'],['Токен мен пароль сақтау','Тек хэштер сақталады'],['SQL мәтінін іздеуге енгізу','Деректер ашылмайды; бос тізім'],['Bandit','Қалған ескерту саны: 0']],[10,7])
    code(doc,"errors = [{'loc':list(e['loc']), 'type':e['type'],\n           'msg':e['msg']} for e in exc.errors()]\ncode = 400 if any(e['type']=='json_invalid' for e in errors) else 422\nreturn JSONResponse(status_code=code, content={'detail':errors})")
    paragraph(doc,'Мен FastAPI тексеру қатесінде бастапқы енгізу мәні қайтарылуы мүмкін екенін ескеріп, жауаптан input және ctx өрістерін алып тастадым. Құпиясөз қате мәтініне де, қолданба журналдарына да әдейі жазылмайды. Uvicorn журналы сұрау жолы мен күй кодын сақтайды; токен URL арқылы жіберілмейді.')
    paragraph(doc,'Bandit bearer сөзін құпиясөз деп белгілеген бір жалған оң нәтиже берді. Бұл HTTP аутентификация түрінің атауы екенін кодтағы түсіндірмемен негіздеп, тек сол жолға B105 ерекшелігін қостым. Басқа тексерістер өшірілген жоқ.')
    paragraph(doc,'Қауіпсіздік шегі: ашық оқу деректері жеке ақпаратқа арналмаған. Сыртқы қолдану алдында HTTPS, кіру әрекетін шектеу және әр пайдаланушының деректерін бөлу қажет. Бұл тексерістер өндірістік қауіпсіздік сертификаты болып саналмайды.')
    page(doc,'5. Жүктемелік тестілеу әдісі')
    paragraph(doc,'Мен Locust арқылы нақты жергілікті HTTP серверге сұрау жібердім. Әр виртуалды пайдаланушы әрекет арасында 0,2–0,8 секунд күтеді. Сценарийлер: тапсырмалар тізімі, SQL сөзімен іздеу, пәндер және оқу журналы. Бұл — оқу әрекеттерінің жүктемесі; пароль хэштеу немесе қатар жазу жүктемесін өлшемейді.')
    table(doc,[['Пайдаланушы','Ұзақтығы, с','Сұрау саны','Қате саны','Орташа, мс','p95, мс']]+[[r['users'],r['duration_seconds'],r['stats']['Request Count'],r['stats']['Failure Count'],f"{float(r['stats']['Average Response Time']):.2f}",r['stats']['95%']] for r in load],[2.5,2.5,3,2.2,3.4,3.4])
    paragraph(doc,'Әр сценарий толық көрсетілген ұзақтықта орындалды. Іске қосылу кезеңі осы уақытқа кіреді; сондықтан барлық пайдаланушы тесттің әр миллисекундында белсенді болды деп есептемеймін. Сұрау жиілігі, пайыздық уақыттар және қателер бастапқы Locust CSV файлдарында сақталған.')
    code(doc,'python -m locust -f tests/locustfile.py --headless --host http://127.0.0.1:8012 -u 100 -r 100 --run-time 180s --csv load-100 --csv-full-history')
    doc.add_heading('Өлшеу шектеулері',level=2)
    paragraph(doc,'Сервер мен жүктеме генераторы бір Windows компьютерінде орындалды. Осы уақытта құжат дайындау сияқты басқа процестер де жұмыс істеді. Сондықтан бұл сандар бір ортадағы салыстырмалы оқу тәжірибесін сипаттайды. Олар интернеттегі жауап уақытын немесе ең жоғары пайдаланушы санын дәлелдемейді.')
    paragraph(doc,'CPU көрсеткіші сервер процесі мен оның еншілес процесіне бір ядроға қатысты пайызбен есептелді. RAM ретінде RSS жедел жад көлемінің ең жоғары мәні алынды. Locust генераторының ресурсы сервер өлшеміне қосылған жоқ.')
    page(doc,'6. Өнімділік графиктері және салыстыру')
    picture(doc,EVIDENCE/'load-chart.png','8.3-сурет. Жауап уақыты мен өткізу қабілеті',height=10)
    table(doc,[['Пайдаланушы','Сұрау/с','CPU орташа, %','CPU ең көп, %','RAM ең көп, МБ']]+[[r['users'],f"{float(r['stats']['Requests/s']):.1f}",f"{r['cpu_average_one_core_percent']:.1f}",f"{r['cpu_peak_one_core_percent']:.1f}",f"{r['rss_peak_mb']:.1f}"] for r in load],[2.5,3,4,3.5,4])
    fifty=next(r for r in load if r['users']==50);hundred=next(r for r in load if r['users']==100)
    paragraph(doc,f"50 пайдаланушыда орташа жауап {float(fifty['stats']['Average Response Time']):.2f} мс, ал 100 пайдаланушыда {float(hundred['stats']['Average Response Time']):.2f} мс болды. p95 тиісінше {fifty['stats']['95%']} және {hundred['stats']['95%']} мс. Қате сұраулар саны: {fifty['stats']['Failure Count']} және {hundred['stats']['Failure Count']}.")
    paragraph(doc,'Өнімділікті жақсарту үшін үлкен тізімдерге беттеу, іздеу өрістеріне сәйкес индекстер және қажет жерде кэш енгізуге болады. Бірнеше пайдаланушы қатар жазатын тұрақты қызмет үшін PostgreSQL қарастыру орынды. Бұл ұсыныстар осы жұмыста толық енгізілген жоқ.')
    page(doc,'7. Автоматты тексеру және қайталануы')
    paragraph(doc,'Соңғы жергілікті іске қосуда 44 pytest тесті өтті. Олардың ішінде бастапқы CRUD, валидация, қауіпсіздік, транзакция rollback және CI оқу тосқауылы бар. Интерфейс сценарийі қосу, іздеу, өзгерту, аяқтау, оқу уақытын сақтау, бөлімдер мен кестені ашу, жою бойынша 14 тексерістен өтті.')
    code(doc,(ROOT/'tests/test_transactions.py').read_text(encoding='utf-8').split('def test_transaction_rollback():',1)[1].strip())
    picture(doc,SHOTS/'ci.jpg','8.4-сурет. Нақты GitHub Actions сәтті нәтижесі',height=7)
    paragraph(doc,'TestClient тесттері жедел жадтағы SQLite пайдаланады. Нақты HTTP сценарийі бөлек уақытша SQLite файлында орындалды. Осы айырмашылық маңызды: біріншісі қолданбаны процестің ішінде, екіншісі желілік сервер арқылы тексереді. Негізгі оқу тапсырмалары жүктемелік сынаққа пайдаланылған жоқ.')
    page(doc,'8. CI тексерісінің қате мен түзетуді анықтауы')
    picture(doc,SHOTS/'ci-failure.jpg','8.5-сурет. Әдейі іске қосылған сәтсіз оқу тексерісі',height=6.8)
    paragraph(doc,'Мен workflow_dispatch параметріндегі training_failure=true мәнімен test_training_quality_gate тестін әдейі сәтсіз еттім. assert шарты орындалмағандықтан pytest тоқтап, контейнерді жинау кезеңі жалғасқан жоқ. Бұл негізгі бизнес-кодты бұзбай сапа тосқауылын көрсетуге мүмкіндік берді.')
    code(doc,"def test_training_quality_gate():\n    assert os.getenv('TRAINING_FAILURE','false').lower() != 'true'")
    paragraph(doc,'Содан кейін training_failure=false мәнімен тексерісті қайта іске қостым. Нәтижелердің идентификаторлары мен қорытындылары төмендегі кестеде берілген. Бұл әрекет тесттің сәтсіздігін байқап, оның себебін ажыратуға мүмкіндік берді.')
    table(doc,[['Іске қосылу','Түрі','Нәтиже']]+[[r['id'],r['event'],r['conclusion']] for r in ci if r['head_sha'].startswith('de8df49')],[5,6,6])
    paragraph(doc,'GitHub Actions XML тест қорытындысын, Bandit JSON файлын және интерфейс нәтижелерін artifact ретінде сақтайды. Жүктемелік сынақтар жеке жергілікті орындауда сақталады. Автоматты интернетке жариялау осы тізбекке қосылмаған, сондықтан бұл нұсқа негізінен CI сапа бақылауын іске асырады.')
    page(doc,'9. Табылған қателер және түзету шешімдері')
    table(doc,[['Мәселе','Түзету','Растау'],['Жазу API-і қорғалмаған','Bearer токенін тексеру','401/403 тесттері'],['Қате жауабы input мәнін шығара алады','Қауіпсіз қате өңдегіші','Құпия маркер жауапта жоқ'],['PUT маршруты болмаған','Толық алмастыру маршруты','Нақты HTTP 200'],['Locust tasks атауы арнайы өріспен қайшы','Әдіс browse_tasks деп өзгерді','Төрт сценарий орындалды'],['Windows CSV кодталуы','PYTHONUTF8=1','CSV өлшемдері дұрыс оқылды'],['Bandit bearer сөзін құпия деп таныды','Тек B105 жолына негізделген ерекшелік','Қалған мәселе 0']],[5,6,6])
    paragraph(doc,'Мен түзетулерді тек сыртқы белгіге қарап емес, қайталанатын сценариймен растадым. Қате енгізуді тексеру мен қауіпсіздік тесті бір-бірін толықтырады: дұрыс дерек форматында да рұқсат жоқ болуы мүмкін, ал рұқсаты бар пайдаланушы қате дерек жіберуі мүмкін.')
    doc.add_heading('Талап пен дәлел сәйкестігі',level=2)
    table(doc,[['Талап','Репозиторийдегі дәлел'],['Кемінде 5 интеграциялық тест','http-results.json: 18 сценарий'],['Кемінде 10 автоматты тест','pytest.xml: 44 тест'],['Кемінде 5 қауіпсіздік сценарийі','tests/test_security.py'],['Жүктемелік сынақтар','load-*_stats.csv, load-summary.json'],['Дерекқор тұтастығы','tests/test_transactions.py'],['Архитектура және сызбалар','docs/diagrams/*.png және *.drawio']],[6,11])
    page(doc,'10. Бақылау сұрақтары')
    qa=[('Интеграциялық тестілеудің мақсаты қандай?','Компоненттер бір-бірімен байланысқанда дерек пен нәтиженің дұрыс өтуін тексеру.'),('Unit пен Integration айырмашылығы қандай?','Unit жеке шағын әрекетті, Integration бірнеше компоненттің бірлескен жұмысын тексереді.'),('HTTP күй кодтары нені білдіреді?','200 — сәтті оқу/өзгерту, 201 — құру, 204 — денесіз сәтті жою, 400 — бұзылған сұрау, 401 — кіру қажет, 403 — құқық жоқ, 404 — нысан жоқ, 422 — мәндер жарамсыз.'),('Жүктемелік тесттің түрлері қандай?','Қалыпты жүктеме, шектен асқан стресс, ұзақ тұрақтылық және кенет өсетін жүктеме сынақтары бар. Бұл жұмыста сатылы төрт қалыпты сценарий орындалды.'),('Response Time және Throughput не көрсетеді?','Біріншісі жауапқа кеткен уақытты, екіншісі секундтағы өңделген сұраулар санын көрсетеді. Бірінің жақсы болуы екіншісінің шексіз екенін білдірмейді.'),('Транзакция тұтастығы қалай сақталады?','Байланысты өзгерістер бір транзакцияда бекітіледі. Қате болса rollback осы транзакцияның өзгерістерін кері қайтарады.'),('Қауіпсіздік тесті не тексереді?','Рұқсатсыз әрекеттерді, қате енгізуді, әлсіз құпиясөзді, рөлді айналып өтуді және құпия деректің шығып кетуін тексереді.'),('pytest не үшін қолданылады?','Сценарийлерді қайталанатын түрде орындап, нақты нәтиже күтілетін шартқа сәйкес екенін assert арқылы тексереді.'),('CI сапаға қалай әсер етеді?','Код өзгерген сайын тест автоматты орындалады. Қате байқалса, келесі жинақтау қадамы тоқтайды.'),('Автоматты тесттің шектеуі қандай?','Тек жазылған шарттар тексеріледі. Пайдаланушыға ыңғайлылықты, барлық қауіптерді және болашақтағы жүктемені толық дәлелдемейді.'),('Жүйе жүктемеге шыдамаса не істеу керек?','Алдымен баяу сұрауды өлшеп, индекстер, беттеу, кэш және дерекқор таңдауын тексеру керек. Содан кейін ғана масштабтау шешімі қабылданады.'),('Нәтижені құжаттау не үшін керек?','Бастапқы шартты, нақты өлшемді және түзету әсерін сақтайды. Басқа адам сол сценарийді қайталап, қорытындыны тексере алады.')]
    for i,(q,a) in enumerate(qa,1):
        p=doc.add_paragraph();p.add_run(f'{i}. {q} ').bold=True;p.add_run(a)
    page(doc,'11. Қорытынды және жалғастыру жоспары')
    paragraph(doc,'Мен OquSpace жүйесін интерфейс, API, дерекқор және қауіпсіздік деңгейінде тексердім. 44 автоматты тест, 14 интерфейс тексерісі және нақты HTTP бойынша 18 сценарий орындалды. Locust нәтижелері төрт жүктеме деңгейінде жиналып, салыстырылды. Сызбалар жүйенің қазіргі құрылымына сәйкес жаңартылды.')
    paragraph(doc,'8-аптада негізгі жақсартулар ретінде тіркелу, жүйеге кіру, жарамдылық мерзімі бар токен, рөлді тексеру, PUT және құпия мәндерді шығармайтын қате жауабы қосылды. Құпиясөз ашық сақталмайды. Өзгеріс енгізу тіркелген пайдаланушыға ғана беріледі.')
    paragraph(doc,'Келесі кезеңде әр студенттің жеке деректерін бөлу, мобильді клиентпен байланыс, тұрақты орналастыру және қосымша оқу мүмкіндіктерін дамытуға болады. Бұл есепте олар орындалған мүмкіндік ретінде көрсетілмейді. 9–11 апталардың нақты талаптары келгенде сол репозиторий жалғастырылады.')
    doc.add_heading('Қорғау реті',level=2)
    for s in ['Архитектура мен ER сызбасын ашып, деректер бағытын түсіндіремін.','Сайтта тапсырма іздеп, тіркелген күйде жаңа тапсырма қосамын.','Swagger арқылы GET және рұқсатсыз әрекеттің жауабын көрсетемін.','Тест нәтижелерін, жүктеме кестесін және 50/100 пайдаланушы графигін салыстырамын.','GitHub Actions ішіндегі әдейі сәтсіз және сәтті тексерістерді көрсетемін.']:paragraph(doc,s)
    doc.add_heading('Пайдаланылған материалдар',level=2)
    for s in ['1–7 аптаның берілген зертханалық әдістемесі.','8-аптаның берілген тапсырмасы: https://chatgpt.com/s/t_6af4005ed7f88191a5fabf3cf1cedc50','FastAPI қауіпсіздік құжаттамасы: https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/','Locust іске қосу құжаттамасы: https://docs.locust.io/en/stable/running-without-web-ui.html','Жобаның коды, тесттері және өлшемдері: '+REPO]:paragraph(doc,s)
    doc.save(OUT/'OquSpace_ZhJ_08.docx')


if __name__=='__main__':
    for n,data in enumerate(json.loads((ROOT/'tools/reports_kk.json').read_text(encoding='utf-8')),1):make_week(n,data)
    make_week8()
    print('8 reports created')
