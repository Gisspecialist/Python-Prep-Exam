import io, json, csv
from pathlib import Path
import streamlit as st
import pandas as pd
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER

APP_DIR=Path(__file__).parent
QUESTIONS=json.loads((APP_DIR/'questions.json').read_text(encoding='utf-8'))
TOTAL=len(QUESTIONS)
st.set_page_config(page_title='Python Professional Exam Centre',page_icon='🐍',layout='wide')
st.markdown("""<style>.block-container{padding-top:1.2rem;max-width:1200px}.exam-card{border:1px solid #d9d9d9;border-radius:12px;padding:1.1rem 1.3rem;margin-bottom:1rem}.small-muted{color:#666;font-size:.9rem}</style>""",unsafe_allow_html=True)
for k,v in {'answers':{},'current':0,'submitted':False,'candidate':'','exam_started':False}.items():
    if k not in st.session_state: st.session_state[k]=v

def score_exam():
    rows=[];score=0
    for i,q in enumerate(QUESTIONS):
        a=st.session_state.answers.get(i,''); ok=a==q['correct']; score+=int(ok)
        rows.append({**q,'user_answer':a,'is_correct':ok})
    return score,rows

def csv_report(rows):
    s=io.StringIO();w=csv.writer(s);w.writerow(['Question','Chapter','Selected','Correct','Result','Explanation'])
    for r in rows:w.writerow([r['id'],r['source_note'],r['user_answer'],r['correct'],'Correct' if r['is_correct'] else 'Incorrect',r['explanation']])
    return s.getvalue().encode('utf-8')

def pdf_report(candidate,score,rows):
    b=io.BytesIO();doc=SimpleDocTemplate(b,pagesize=letter,rightMargin=42,leftMargin=42,topMargin=42,bottomMargin=42)
    styles=getSampleStyleSheet();title=ParagraphStyle('T',parent=styles['Title'],alignment=TA_CENTER,fontSize=18);n=ParagraphStyle('N',parent=styles['BodyText'],fontSize=9,leading=12)
    story=[Paragraph('Python Professional Exam Centre – Results',title),Paragraph(f"Candidate: {candidate or 'Not provided'}",n),Paragraph(f"Score: {score}/{TOTAL} ({score/TOTAL*100:.2f}%)",n),Spacer(1,12)]
    for r in rows:
        story.append(Paragraph(f"<b>{r['id']}. {r['question']}</b>",n))
        for j,opt in enumerate(r['options']):
            lab='ABCD'[j];mark=(' [Correct]' if lab==r['correct'] else '')+(' [Selected]' if lab==r['user_answer'] else '')
            story.append(Paragraph(f"{lab}. {opt}{mark}",n))
        story.append(Paragraph(f"<b>Explanation:</b> {r['explanation']}",n));story.append(Spacer(1,8))
    doc.build(story);return b.getvalue()

def goto(i):st.session_state.current=max(0,min(TOTAL-1,i))

st.sidebar.title('Exam Centre')
page=st.sidebar.radio('Navigation',['Take Exam','Overview / Go To','Results','Study Question Bank'])
answered=sum(1 for v in st.session_state.answers.values() if v in 'ABCD')
st.sidebar.metric('Answered',f'{answered}/{TOTAL}');st.sidebar.progress(answered/TOTAL)
st.sidebar.caption('Source fidelity note: this bank follows the attached 2017 Tutorials Point book, including Python 2-era material where the book uses it.')
st.title('🐍 Python Professional Exam Centre')
st.caption('500 MCQs • A–D answers • explanations • Previous/Next • all-question overview • direct go-to')

if page=='Take Exam':
    if not st.session_state.exam_started:
        st.subheader('Candidate setup')
        cand=st.text_input('Candidate name',value=st.session_state.candidate)
        if st.button('Start / Continue Exam',type='primary'):
            st.session_state.candidate=cand.strip();st.session_state.exam_started=True;st.rerun()
        st.info('Selections are retained when you move forward, backward, or use the overview. Correct answers remain hidden until submission.')
    else:
        i=st.session_state.current;q=QUESTIONS[i]
        c1,c2,c3=st.columns([1,1,3]);c1.metric('Question',f'{i+1}/{TOTAL}');c2.metric('Chapter',q['chapter']);c3.progress((i+1)/TOTAL)
        st.markdown(f"<div class='exam-card'><b>{i+1}. {q['question']}</b><br><span class='small-muted'>{q['source_note']}</span></div>",unsafe_allow_html=True)
        labels=['A','B','C','D'];cur=st.session_state.answers.get(i);ind=labels.index(cur) if cur in labels else None
        choice=st.radio('Select one answer:',labels,index=ind,key=f'radio_{i}',format_func=lambda x:f"{x}. {q['options'][labels.index(x)]}")
        if choice:st.session_state.answers[i]=choice
        a,b,c,d=st.columns([1,1,1,2])
        with a:
            if st.button('← Previous',disabled=i==0,use_container_width=True):goto(i-1);st.rerun()
        with b:
            if st.button('Next →',disabled=i==TOTAL-1,type='primary',use_container_width=True):goto(i+1);st.rerun()
        with c:st.button('Use Overview page',use_container_width=True)
        with d:
            jump=st.number_input('Go directly to question',1,TOTAL,i+1,1,label_visibility='collapsed')
            if st.button('Go',use_container_width=True):goto(int(jump)-1);st.rerun()
        st.divider();confirm=st.checkbox('I am ready to submit the entire exam for scoring.')
        if st.button('Submit Exam',disabled=not confirm):st.session_state.submitted=True;st.rerun()

elif page=='Overview / Go To':
    st.subheader('All-question overview')
    st.write('Review every question number, chapter, status, and selected A/B/C/D answer. You can change answers directly in the table, then jump to any question.')
    data=[]
    for i,q in enumerate(QUESTIONS):
        a=st.session_state.answers.get(i,'');data.append({'Question':i+1,'Chapter':f"{q['chapter']}. {q['chapter_name']}",'Selected Answer':a,'Status':'Answered' if a else 'Unanswered'})
    df=pd.DataFrame(data)
    edited=st.data_editor(df,hide_index=True,use_container_width=True,height=520,disabled=['Question','Chapter','Status'],column_config={'Selected Answer':st.column_config.SelectboxColumn('Selected Answer',options=['','A','B','C','D'])})
    if st.button('Apply overview answer changes',type='primary'):
        for _,r in edited.iterrows():
            i=int(r['Question'])-1;v=r['Selected Answer'] if isinstance(r['Selected Answer'],str) else ''
            if v in 'ABCD':st.session_state.answers[i]=v
            else:st.session_state.answers.pop(i,None)
        st.success('Selections updated.')
    opts=[f"Q{i+1:03d} • Ch {q['chapter']} {q['chapter_name']} • selected: {st.session_state.answers.get(i,'—')}" for i,q in enumerate(QUESTIONS)]
    pick=st.selectbox('Go to a question',opts); target=opts.index(pick)
    if st.button('Open selected question'):goto(target);st.session_state.exam_started=True;st.success(f'Question {target+1} selected. Choose “Take Exam” in the sidebar.')

elif page=='Results':
    st.subheader('Exam results')
    if not st.session_state.submitted:st.warning('Submit the exam first. Correct answers and explanations are hidden until submission.')
    else:
        score,rows=score_exam();pct=score/TOTAL*100
        a,b,c=st.columns(3);a.metric('Score',f'{score}/{TOTAL}');b.metric('Percentage',f'{pct:.2f}%');c.metric('Answered',f'{answered}/{TOTAL}')
        st.download_button('Download result report (PDF)',pdf_report(st.session_state.candidate,score,rows),'Python_Exam_Result.pdf','application/pdf')
        st.download_button('Download result details (CSV)',csv_report(rows),'Python_Exam_Result.csv','text/csv')
        filt=st.radio('Show',['All','Incorrect only','Correct only'],horizontal=True)
        for r in rows:
            if filt=='Incorrect only' and r['is_correct']:continue
            if filt=='Correct only' and not r['is_correct']:continue
            with st.expander(f"{'✅' if r['is_correct'] else '❌'} Q{r['id']}: {r['question'][:110]}"):
                st.write(f"Your answer: **{r['user_answer'] or 'No answer'}**")
                ci='ABCD'.index(r['correct']);st.write(f"Correct answer: **{r['correct']}** — {r['options'][ci]}");st.info(r['explanation']);st.caption(r['source_note'])

else:
    st.subheader('Study / answer-key view')
    st.warning('This page exposes correct answers. For controlled examination use, remove or password-protect it before deployment.')
    chapter=st.selectbox('Chapter',['All']+[f'{c}. {n}' for c,n in sorted(set((q['chapter'],q['chapter_name']) for q in QUESTIONS))]);search=st.text_input('Search')
    shown=0
    for q in QUESTIONS:
        if chapter!='All' and not chapter.startswith(f"{q['chapter']}."):continue
        hay=(q['question']+' '+q['explanation']+' '+' '.join(q['options'])).lower()
        if search and search.lower() not in hay:continue
        shown+=1
        with st.expander(f"Q{q['id']}: {q['question'][:110]}"):
            for j,opt in enumerate(q['options']):st.write(f"**{'ABCD'[j]}.** {opt}{' ✅' if 'ABCD'[j]==q['correct'] else ''}")
            st.info(q['explanation']);st.caption(q['source_note'])
    st.caption(f'{shown} question(s) shown.')
