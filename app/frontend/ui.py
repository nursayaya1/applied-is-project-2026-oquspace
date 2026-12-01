import html
import os
from datetime import date, timedelta

import pandas as pd
import requests
import streamlit as st

BASE_URL = os.getenv('BACKEND_URL', 'http://127.0.0.1:8000').rstrip('/')
REPO = 'https://github.com/nursayaya1/applied-is-project-2026-oquspace'
STATUS = {'todo': 'Жоспарда', 'in_progress': 'Орындалуда', 'done': 'Аяқталды'}
PRIORITY = {1: 'Төмен', 2: 'Орташа', 3: 'Жоғары'}
TODAY = date.today()
st.set_page_config(page_title='OquSpace · Оқуың өз қолыңда', page_icon='✦', layout='wide')
st.markdown("""<style>
.block-container{max-width:1280px;padding-top:3.5rem;padding-bottom:3rem}
html,body,[class*="css"]{font-family:Arial,sans-serif}
h1,h2,h3{letter-spacing:-.04em} h1{font-size:2.7rem!important}
[data-testid="stSidebar"]{background:#f0eefb;border-right:1px solid #e0dcef}
[data-testid="stSidebar"] [data-testid="stRadio"] label{padding:7px 0}
[data-testid="stMetric"]{background:#fff;border:1px solid #e8e5f0;border-radius:18px;padding:18px}
[data-testid="stMetricValue"]{color:#4940a5}
[data-testid="stForm"]{background:#fff;border-radius:18px}
[data-testid="stVerticalBlockBorderWrapper"]>div{border-radius:18px}
.brand{font-size:32px;font-weight:800;letter-spacing:-1.8px;color:#302365}
.brand span{color:#7565da}.kicker{font-size:12px;letter-spacing:.15em;color:#7565a1;text-transform:uppercase}
.hero{display:flex;gap:20px;justify-content:space-between;align-items:center;padding:32px 36px;border-radius:24px;background:#e9e4fc;margin:16px 0 24px;overflow:hidden}
.hero h1{line-height:1.1;color:#302365;margin:8px 0 14px}.hero p{color:#655c82;max-width:550px;font-size:17px}
.orbit{width:140px;height:140px;border:1px solid #bcb0e9;border-radius:50%;display:grid;place-items:center;flex-shrink:0;transform:rotate(-12deg);font-size:64px;color:#7764d9;background:#f4f1ff;box-shadow:18px 8px 0 #d8cef6}
.pill{display:inline-block;border-radius:20px;padding:5px 10px;background:#eeeafa;color:#665398;font-size:12px;margin:0 5px 7px 0}
.pill.late{background:#fff0ed;color:#ad5a47}.pill.done{background:#e7f5ef;color:#337660}
.task-title{font-weight:700;font-size:19px;color:#312b49;margin:6px 0 10px;line-height:1.3}
.muted{font-size:13px;color:#827b91}.task-note{color:#716a80;font-size:14px;min-height:38px}
.weekday{padding:16px;background:#f0eefb;border-radius:12px;margin-bottom:12px;color:#514279}
button{min-height:40px!important}
@media(max-width:700px){.hero{padding:22px}.hero h1{font-size:2rem!important}.orbit{display:none}.block-container{padding-top:3rem}.task-note{min-height:0}}
</style>""", unsafe_allow_html=True)


def api(method, path, **kwargs):
    try:
        token = st.session_state.get('access_token')
        if token:
            kwargs['headers'] = {'Authorization': f'Bearer {token}'}
        response = requests.request(method, BASE_URL + path, timeout=12, **kwargs)
        response.raise_for_status()
        return response.json() if response.content else True
    except requests.HTTPError as error:
        try:
            detail = error.response.json().get('detail')
            if isinstance(detail, list):
                detail = 'Міндетті өрістерді, күнді және сандық мәндерді тексеріңіз.'
        except ValueError:
            detail = 'Сервер сұрауды өңдей алмады.'
        st.error(f'Әрекет орындалмады: {detail}')
    except requests.RequestException:
        st.error('Серверге қосылу мүмкін болмады. Серверді іске қосып, бетті жаңартыңыз.')
    return None


def saved(message):
    st.session_state['notice'] = message
    st.rerun()


def go(page):
    st.session_state['page'] = page


with st.sidebar:
    st.markdown('<div class="brand">✦ Oqu<span>Space</span></div>', unsafe_allow_html=True)
    st.caption('Студенттің оқу көмекшісі')
    st.divider()
    page = st.radio('Мәзір', ['Басты бет', 'Тапсырмалар', 'Апталық жоспар', 'Оқу журналы', 'Пәндер', 'Нәтижелер', 'Жоба туралы'], key='page', label_visibility='collapsed')
    st.divider()
    st.markdown('**Кішкентай қадам. Үлкен нәтиже.**')
    st.caption('Бүгінгі жоспарыңды реттеп, маңыздысына уақыт бөл.')
    st.caption('Нұрсая Жұматай · ИС 24 а1')
    st.divider()
    if st.session_state.get('access_token'):
        st.caption(f'Кірген пайдаланушы: {st.session_state.get("username", "студент")}')
        if st.button('Жүйеден шығу'):
            api('DELETE', '/auth/logout')
            st.session_state.pop('access_token', None)
            st.session_state.pop('username', None)
            st.rerun()
    else:
        st.caption('Көру ашық. Өзгеріс енгізу үшін жүйеге кіріңіз.')
        with st.expander('Кіру немесе тіркелу'):
            mode = st.radio('Тіркелгі әрекеті', ['Кіру', 'Тіркелу'])
            with st.form('auth'):
                username = st.text_input('Пайдаланушы аты', help='3–40 латын әрпі, сан немесе төменгі сызық')
                password = st.text_input('Құпиясөз', type='password', help='Кемінде 10 таңба, әріп және сан')
                if st.form_submit_button('Жалғастыру'):
                    credentials = {'username':username, 'password':password}
                    registered = mode == 'Кіру' or api('POST','/auth/register',json=credentials)
                    if registered:
                        result = api('POST','/auth/login',json=credentials)
                        if result:
                            st.session_state['access_token'] = result['access_token']
                            st.session_state['username'] = username
                            st.rerun()

if 'notice' in st.session_state:
    st.success(st.session_state.pop('notice'))
subjects = api('GET', '/subjects')
types = api('GET', '/task-types')
tasks = api('GET', '/tasks')
sessions = api('GET', '/study-sessions')
if any(value is None for value in [subjects, types, tasks, sessions]):
    if st.button('Қайта қосылу'): st.rerun()
    st.stop()
subject_names = {x['id']: x['name'] for x in subjects}
type_names = {x['id']: x['name'] for x in types}
active = [x for x in tasks if x['status'] != 'done']
completed = len(tasks)-len(active)


def deadline(task):
    days = (date.fromisoformat(task['due_date'])-TODAY).days
    if task['status'] == 'done': return 'Аяқталды'
    if days < 0: return f'{-days} күнге кешікті'
    if days == 0: return 'Бүгін тапсыру'
    if days == 1: return 'Ертең тапсыру'
    return f'{days} күн қалды'


def task_card(task, prefix):
    with st.container(border=True):
        late = task['due_date'] < str(TODAY) and task['status'] != 'done'
        esc = html.escape
        badge = 'done' if task['status'] == 'done' else 'late' if late else ''
        st.markdown(f'<span class="pill">{esc(subject_names[task["subject_id"]])}</span><span class="pill {badge}">{deadline(task)}</span><div class="task-title">{esc(task["title"])}</div><div class="task-note">{esc(task["description"][:150])}</div>', unsafe_allow_html=True)
        st.caption(f'{type_names[task["type_id"]]} · {task["estimated_minutes"]} минут · {PRIORITY[task["priority"]]} басымдық')
        st.caption(f'{task["due_date"]} · {STATUS[task["status"]]}')
        target = 'todo' if task['status'] == 'done' else 'done'
        if st.button('Қайта жоспарлау' if target == 'todo' else 'Аяқталды деп белгілеу', key=f'{prefix}-{task["id"]}', width='stretch'):
            if api('PATCH', f'/tasks/{task["id"]}', json={'status': target}): saved('Тапсырма күйі жаңартылды')


def task_form(existing=None):
    p = existing or {}
    with st.form('edit' if existing else 'add', clear_on_submit=not existing):
        title = st.text_input('Тапсырма атауы *', p.get('title', ''), max_chars=100)
        a,b = st.columns(2)
        subject_ids, type_ids = list(subject_names), list(type_names)
        subject = a.selectbox('Пән', subject_ids, index=subject_ids.index(p.get('subject_id', subject_ids[0])), format_func=subject_names.get)
        kind = b.selectbox('Тапсырма түрі', type_ids, index=type_ids.index(p.get('type_id', type_ids[0])), format_func=type_names.get)
        due = a.date_input('Тапсыру күні', date.fromisoformat(p['due_date']) if existing else TODAY+timedelta(days=1))
        priority = b.selectbox('Басымдық', list(PRIORITY), index=p.get('priority',2)-1, format_func=PRIORITY.get)
        minutes = a.number_input('Жоспарланған уақыт, минут', 1, 1440, p.get('estimated_minutes',60))
        status = b.selectbox('Күйі', list(STATUS), index=list(STATUS).index(p.get('status','todo')), format_func=STATUS.get)
        description = st.text_area('Тапсырма сипаттамасы', p.get('description',''), max_chars=3000)
        if st.form_submit_button('Өзгерістерді сақтау' if existing else 'Тапсырманы қосу', type='primary'):
            if not title.strip(): st.error('Тапсырманың атауын енгізіңіз')
            else:
                payload = dict(title=title, description=description, subject_id=subject, type_id=kind,
                               due_date=due.isoformat(), priority=priority, estimated_minutes=minutes, status=status)
                if api('PATCH' if existing else 'POST', f'/tasks/{p["id"]}' if existing else '/tasks', json=payload):
                    saved('Тапсырма сақталды')


if page == 'Басты бет':
    st.markdown('<div class="kicker">СЕНІҢ ОҚУ КЕҢІСТІГІҢ</div><div class="hero"><div><h1>Оқуың өз қолыңда.<br>Бәрін ретімен баста.</h1><p>Тапсырмаларыңды жоспарла, мерзімдерді бақыла және әр күнгі еңбегіңнің нәтижесін көр.</p></div><div class="orbit">✦</div></div>', unsafe_allow_html=True)
    a,b,c,d = st.columns(4)
    a.metric('Белсенді тапсырма',len(active))
    b.metric('Бүгін тапсыру',sum(t['due_date']==str(TODAY) for t in active))
    c.metric('Аяқталған жұмыс',completed)
    d.metric('Осы аптада, минут',sum(s['minutes'] for s in sessions if str(TODAY-timedelta(days=TODAY.weekday())) <= s['studied_on'] <= str(TODAY)))
    left,right=st.columns([3,1])
    left.subheader('Алдымен маңыздысы')
    right.button('Барлық тапсырмалар →',on_click=go,args=('Тапсырмалар',),width='stretch')
    st.caption('Мерзімі жақын жұмыстардан баста. Әр аяқталған тапсырма — алға басқан қадам.')
    featured=sorted(active,key=lambda t:(t['due_date'],-t['priority']))[:3]
    for col, task in zip(st.columns(3), featured):
        with col: task_card(task,'home')
    if not active: st.success('Барлық тапсырма аяқталды. Жаңа мақсатыңды жоспарлай аласың!')
    st.subheader('Жалпы ілгерілеу')
    st.progress(completed/len(tasks) if tasks else 0,text=f'{len(tasks)} тапсырманың {completed} тапсырмасы аяқталды')

elif page == 'Тапсырмалар':
    st.title('Тапсырмалар')
    st.caption('Бір тізім. Нақты жоспар. Бос ой.')
    browse,add,edit=st.tabs(['Барлық тапсырмалар','Жаңа тапсырма','Өзгерту немесе жою'])
    with browse:
        a,b,c=st.columns([2,1,1])
        search=a.text_input('Атауы бойынша іздеу',placeholder='Мысалы, SQL')
        subject=b.selectbox('Пән бойынша сүзу',[None]+list(subject_names),format_func=lambda x:subject_names.get(x,'Барлық пәндер'))
        status=c.selectbox('Күйі бойынша сүзу',[None]+list(STATUS),format_func=lambda x:STATUS.get(x,'Барлық күйлер'))
        with st.expander('Қосымша сүзгілер'):
            a,b,c=st.columns(3)
            kind=a.selectbox('Түрі бойынша сүзу',[None]+list(type_names),format_func=lambda x:type_names.get(x,'Барлық түрлер'))
            low=b.number_input('Ең аз уақыт, минут',0,1440,0)
            high=c.number_input('Ең көп уақыт, минут',0,1440,1440)
        params=dict(search=search,min_minutes=low,max_minutes=high)
        if subject is not None: params['subject_id']=subject
        if status is not None: params['status']=status
        if kind is not None: params['type_id']=kind
        filtered=api('GET','/tasks',params=params)
        if filtered is not None:
            st.caption(f'Табылған тапсырмалар: {len(filtered)}')
            view=st.radio('Көрсету түрі',['Карточкалар','Кесте'],horizontal=True)
            if not filtered: st.info('Тапсырма табылмады. Іздеу сөзін немесе сүзгілерді өзгертіңіз.')
            elif view=='Кесте':
                rows=[{'Атауы':t['title'],'Пән':subject_names[t['subject_id']],'Түрі':type_names[t['type_id']],
                       'Күні':t['due_date'],'Күйі':STATUS[t['status']],'Басымдық':PRIORITY[t['priority']],
                       'Минут':t['estimated_minutes']} for t in filtered]
                frame=pd.DataFrame(rows)
                st.dataframe(frame,hide_index=True,width='stretch')
                st.download_button('CSV кестесін жүктеу',frame.to_csv(index=False).encode('utf-8-sig'),'oquspace-tasks.csv','text/csv')
            else:
                for offset in range(0,len(filtered),3):
                    for col,task in zip(st.columns(3),filtered[offset:offset+3]):
                        with col: task_card(task,'list')
    with add: task_form()
    with edit:
        if tasks:
            selected=st.selectbox('Тапсырманы таңдаңыз',[t['id'] for t in tasks],format_func=lambda i:next(f'{t["title"]} · №{i}' for t in tasks if t['id']==i))
            task_form(next(t for t in tasks if t['id']==selected))
            st.divider()
            confirm=st.checkbox('Тапсырманы және оның оқу жазбаларын жою',key=f'delete-{selected}')
            if st.button('Тапсырманы жою',disabled=not confirm):
                if api('DELETE',f'/tasks/{selected}'): saved('Тапсырма және оған қатысты жазбалар жойылды')
        else: st.info('Алдымен жаңа тапсырма қосыңыз.')

elif page=='Апталық жоспар':
    st.title('Апталық жоспар')
    st.caption('Аптадағы жүктемені алдын ала көріп, уақытыңды бөл.')
    selected=st.date_input('Аптаны таңдау',TODAY)
    start=selected-timedelta(days=selected.weekday())
    days=['Дүйсенбі','Сейсенбі','Сәрсенбі','Бейсенбі','Жұма','Сенбі','Жексенбі']
    show_done=st.checkbox('Аяқталған тапсырмаларды көрсету',value=True)
    for offset in range(7):
        current=start+timedelta(days=offset)
        items=[t for t in tasks if t['due_date']==str(current) and (show_done or t['status']!='done')]
        with st.container(border=True):
            st.markdown(f'**{days[offset]} · {current.strftime("%d.%m")}**' + (' · Бүгін' if current==TODAY else ''))
            if not items: st.caption('Жоспарланған тапсырма жоқ')
            for task in items:
                a,b,c=st.columns([3,2,1])
                a.write(task['title']); b.caption(f'{subject_names[task["subject_id"]]} · {task["estimated_minutes"]} минут')
                c.caption(STATUS[task['status']])
    overdue=[t for t in active if t['due_date']<str(TODAY)]
    if overdue:
        st.warning(f'Мерзімі өткен тапсырмалар: {len(overdue)}. Оларды тапсырмалар бөлімінде қайта жоспарлауға болады.')

elif page=='Оқу журналы':
    st.title('Оқу журналы')
    st.caption('Бүгін не үйрендің? Бөлген уақытыңды жазып отыр.')
    if tasks:
        with st.form('study',clear_on_submit=True):
            task_id=st.selectbox('Оқыған тапсырма',[t['id'] for t in tasks],format_func=lambda i:next(t['title'] for t in tasks if t['id']==i))
            a,b=st.columns(2)
            minutes=a.number_input('Оқыған уақыт, минут',1,720,25)
            studied=b.date_input('Оқу күні',TODAY,max_value=TODAY)
            note=st.text_input('Не істедім?',max_chars=1000,placeholder='Мысалы, үш есеп шығардым')
            if st.form_submit_button('Оқу уақытын сақтау',type='primary'):
                if api('POST',f'/tasks/{task_id}/sessions',json=dict(minutes=minutes,studied_on=str(studied),note=note)):
                    saved('Оқу уақыты журналға қосылды')
    else: st.info('Оқу уақытын жазу үшін алдымен тапсырма қосыңыз.')
    if sessions:
        names={t['id']:t['title'] for t in tasks}
        st.dataframe(pd.DataFrame([{'Күні':s['studied_on'],'Тапсырма':names.get(s['task_id'],''),'Минут':s['minutes'],'Жазба':s['note']} for s in sessions]),hide_index=True,width='stretch')
    else: st.info('Оқу жазбалары әзірге жоқ.')

elif page=='Пәндер':
    st.title('Менің пәндерім')
    st.caption('Әр пәннің тапсырмалары мен орындалу барысы бір жерде.')
    for subject in subjects:
        items=[t for t in tasks if t['subject_id']==subject['id']]
        done=sum(t['status']=='done' for t in items)
        with st.container(border=True):
            st.subheader(subject['name'])
            if subject['teacher']: st.caption(f'Оқытушы: {subject["teacher"]}')
            st.progress(done/len(items) if items else 0,text=f'{len(items)} тапсырма · {done} аяқталды')
    with st.expander('Жаңа пән қосу'):
        with st.form('subject',clear_on_submit=True):
            name=st.text_input('Пән атауы',max_chars=80)
            teacher=st.text_input('Оқытушының аты-жөні',max_chars=100)
            if st.form_submit_button('Пәнді қосу'):
                if not name.strip(): st.error('Пән атауын енгізіңіз')
                elif api('POST','/subjects',json={'name':name,'teacher':teacher}): saved('Жаңа пән қосылды')

elif page=='Нәтижелер':
    st.title('Менің нәтижелерім')
    st.caption('Бәсекелесің — кешегі өзің. Ілгерілеуіңді бақыла.')
    a,b,c=st.columns(3)
    a.metric('Барлық оқу уақыты',f'{sum(s["minutes"] for s in sessions)} мин')
    b.metric('Аяқталған үлесі',f'{round(completed/len(tasks)*100) if tasks else 0}%')
    c.metric('Оқыған күндер',len({s['studied_on'] for s in sessions}))
    st.subheader('Соңғы 7 күндегі оқу уақыты')
    series=[{'Күні':str(TODAY-timedelta(days=i)),'Минут':sum(s['minutes'] for s in sessions if s['studied_on']==str(TODAY-timedelta(days=i)))} for i in reversed(range(7))]
    st.bar_chart(pd.DataFrame(series),x='Күні',y='Минут',color='#7867cf')
    st.subheader('Пәндер бойынша ілгерілеу')
    for subject in subjects:
        items=[t for t in tasks if t['subject_id']==subject['id']]
        done=sum(t['status']=='done' for t in items)
        st.progress(done/len(items) if items else 0,text=f'{subject["name"]}: {done}/{len(items)}')

else:
    st.title('OquSpace туралы')
    st.write('Мен OquSpace жобасын студенттің күнделікті оқуын реттеуге көмектесу үшін жасадым. Пәндер, тапсырмалар, тапсыру мерзімдері және оқу уақыты бір жерде сақталады.')
    st.write('Тапсырма қосып, басымдығын белгілеймін. Апталық жоспарда жақын мерзімдерді көремін. Оқу журналында жұмсаған уақытымды жазып, нәтижелер бөлімінде ілгерілеуімді бақылаймын.')
    st.markdown('**Авторы:** Нұрсая Жұматай  \n**Тобы:** ИС 24 а1')
    st.link_button('GitHub-тағы жоба коды',REPO)
    st.caption('Ортақ оқу көрсетілімі: тіркелген студенттер бір тапсырмалар кеңістігінде жұмыс істейді. Жеке құпия деректерді енгізбеңіз.')
